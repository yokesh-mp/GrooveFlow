import os
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth

load_dotenv()

SCOPE = (
    "user-read-playback-state "
    "user-modify-playback-state "
    "user-read-recently-played "
    "playlist-modify-public "
    "playlist-modify-private"
)

def run_auth_flow():
    CACHE_FILENAME = ".spotify_token_cache"

    try:
        client_id = os.getenv("SPOTIPY_CLIENT_ID")
        client_secret = os.getenv("SPOTIPY_CLIENT_SECRET")
        redirect_uri = os.getenv("SPOTIPY_REDIRECT_URI")

        if not all([client_id, client_secret, redirect_uri]):
            print("❌ ERROR: Missing Spotify credentials in .env")
            return

        auth_manager = SpotifyOAuth(
            scope=SCOPE,
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            cache_path=CACHE_FILENAME,
        )

        print("\n--- SPOTIFY AUTHENTICATION ---")
        print("A browser window will open. Please authorize access.")
        print("----------------------------------------")

        token_info = auth_manager.get_access_token(as_dict=True, check_cache=False)

        if token_info and "refresh_token" in token_info:
            print("\n✅ Authentication Successful!")
            print(f"Token saved to: {CACHE_FILENAME}")
        else:
            print("\n❌ Authentication failed. No refresh token returned.")

    except Exception as e:
        print(f"\nAuth error: {e}")
        print(f"Tip: Ensure Redirect URI matches EXACTLY: {os.getenv('SPOTIPY_REDIRECT_URI')}")

if __name__ == "__main__":
    run_auth_flow()
