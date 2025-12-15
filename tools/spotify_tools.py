import os
import time
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from typing import Optional, List, Dict

load_dotenv()

CLIENT_CACHE_PATH = ".spotify_token_cache"

# --- Spotify Scope ---
SCOPE = (
    "user-read-playback-state "
    "user-modify-playback-state "
    "user-read-recently-played "
    "user-top-read "
    "playlist-modify-public "
    "playlist-modify-private"
)

# --- Initialize Spotify Client ---
def get_spotify_client():
    try:
        sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
            scope=SCOPE,
            client_id=os.getenv("SPOTIPY_CLIENT_ID"),
            client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
            redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
            cache_path=CLIENT_CACHE_PATH,
            show_dialog=False
        ))
        return sp
    except Exception as e:
        print(f"Error initializing Spotify client: {e}")
        return None

spotify_client = get_spotify_client()

# --- Device Helper ---
def get_active_device_id() -> Optional[str]:
    manual_id = os.getenv("SPOTIFY_DEVICE_ID")
    if manual_id:
        return manual_id

    if spotify_client is None:
        return None

    try:
        devices = spotify_client.devices()
        if not devices or not devices.get('devices'):
            return None

        for device in devices['devices']:
            if device['is_active']:
                return device['id']
        return devices['devices'][0]['id']
    except Exception as e:
        print(f"Error fetching devices: {e}")
        return None

# --- Skip Blacklist & Playback Tracking ---
SKIP_BLACKLIST: set = set()
LAST_TRACK_ID: Optional[str] = None
LAST_TRACK_START: Optional[float] = None

# --- Cached Top Tracks from last 30 days ---
USER_TOP_TRACKS: List[Dict] = []

def load_user_top_tracks():
    global USER_TOP_TRACKS
    if spotify_client is None:
        print("Spotify client not connected. Cannot fetch top tracks.")
        return
    
    try:
        results = spotify_client.current_user_top_tracks(limit=50, time_range='short_term')
        tracks = results.get('items', [])
        USER_TOP_TRACKS = tracks
        print(f"[GrooveFlow] Loaded {len(tracks)} tracks from your last 30 days of listening.")
    except Exception as e:
        print(f"Error loading user top tracks: {e}")

# Load tracks immediately on startup
load_user_top_tracks()

# --- Playback & Queue Tools ---
def start_playback(uri: str, device_id: Optional[str] = None) -> str:
    if spotify_client is None:
        return "Error: Spotify client not connected."

    target_device_id = device_id if device_id else get_active_device_id()
    if not target_device_id:
        return "Error: No Spotify device found. Please open Spotify on one of your devices."

    try:
        spotify_client.transfer_playback(target_device_id, force_play=True)

        if ":track:" in uri:
            spotify_client.start_playback(uris=[uri], device_id=target_device_id)
        elif ":album:" in uri or ":playlist:" in uri or ":artist:" in uri:
            spotify_client.start_playback(context_uri=uri, device_id=target_device_id)
        else:
            return "Error: Invalid Spotify URI type for playback."

        global LAST_TRACK_ID, LAST_TRACK_START
        LAST_TRACK_ID = uri
        LAST_TRACK_START = time.time()
        return f"Playback started on device {target_device_id[:8]}..."
    except Exception as e:
        return f"Playback error: {e}. Failed to control device {target_device_id[:8]}."

def pause_playback() -> str:
    if spotify_client is None:
        return "Error: Spotify client not connected."
    try:
        spotify_client.pause_playback()
        return "Playback paused."
    except Exception as e:
        return f"Pause error: {e}"

def add_to_queue(track_uri: str) -> str:
    if spotify_client is None:
        return "Error: Spotify client not connected."
    try:
        spotify_client.add_to_queue(uri=track_uri)
        return f"Track added to queue: {track_uri}"
    except Exception as e:
        return f"Queue error: {e}"

def search_for_uri(query: str, type: str = "track") -> str:
    if spotify_client is None:
        return "Error: Spotify client not connected."
    try:
        results = spotify_client.search(q=query + " tag:tamil", limit=1, type=type, market="IN")
        items = results.get(f'{type}s', {}).get('items', [])
        if items:
            uri = items[0]['uri']
            return uri
        else:
            return f"No {type} found for query: {query}"
    except Exception as e:
        return f"Search error: {e}"

# --- Skip Detection ---
def detect_skip():
    """
    Polls Spotify every 2 seconds. If previous track duration < 20s, mark it as skipped.
    """
    global LAST_TRACK_ID, LAST_TRACK_START

    if spotify_client is None or LAST_TRACK_ID is None:
        return

    try:
        playback = spotify_client.current_playback()
        if not playback or not playback.get('item'):
            return

        current_id = playback['item']['uri']
        if current_id != LAST_TRACK_ID:
            elapsed = time.time() - LAST_TRACK_START if LAST_TRACK_START else 0
            if elapsed < 20:  # Track skipped
                SKIP_BLACKLIST.add(LAST_TRACK_ID)
            LAST_TRACK_ID = current_id
            LAST_TRACK_START = time.time()
    except Exception as e:
        print(f"Skip detection error: {e}")

# --- Personalized Tamil Queue ---
def create_smarter_queue_from_history() -> str:
    """
    Curates a Tamil playlist based on cached last 30 days listening history, excluding skipped tracks.
    """
    if spotify_client is None:
        return "Error: Spotify client not connected."

    try:
        tracks = USER_TOP_TRACKS
        if not tracks:
            return "No top tracks loaded. Please restart GrooveFlow to fetch your history."

        # Filter Tamil tracks & exclude skipped
        tamil_tracks = [
            t for t in tracks
            if 'tamil' in (t.get('album', {}).get('name', '').lower() + t.get('name', '').lower())
        ]
        filtered_tracks = [t['uri'] for t in tamil_tracks if t['uri'] not in SKIP_BLACKLIST]

        if not filtered_tracks:
            return "No Tamil tracks found in your top 30 days, or all were skipped."

        # Start playback with first track
        first_track = filtered_tracks.pop(0)
        start_playback(first_track)

        # Add rest to queue
        for track_uri in filtered_tracks:
            add_to_queue(track_uri)

        return f"Smart Tamil queue created with {len(filtered_tracks)+1} tracks."
    except Exception as e:
        return f"Error creating queue: {e}"

# --- Endless Tamil Radio Mode ---
def tamil_radio_mode():
    """
    Continuously plays Tamil music based on history and skip blacklist.
    """
    if spotify_client is None:
        return "Spotify client not connected."

    while True:
        detect_skip()  # Update blacklist
        playback = spotify_client.current_playback()
        if not playback or playback['is_playing'] is False:
            create_smarter_queue_from_history()
        time.sleep(2)

# --- Exported Tools for GrooveFlow / ADK ---
GROOVEFLOW_TOOLS = [
    start_playback,
    pause_playback,
    add_to_queue,
    search_for_uri,
    create_smarter_queue_from_history,
    tamil_radio_mode
]
