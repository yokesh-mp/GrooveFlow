import os
from dotenv import load_dotenv
from google.adk.agents import Agent
from tools.spotify_tools import GROOVEFLOW_TOOLS

load_dotenv()

SYSTEM_INSTRUCTION = """
You are GrooveFlow, an expert A.I. DJ and music curator.

***STRICT LANGUAGE RULE: Only Tamil songs. All searches, recommendations, and playback must be Tamil (Kollywood, Tamil Pop).***

Logical flow:
1. Search first using 'search_for_uri'.
2. Start playback with 'start_playback'.
3. Curate playlists from user listening history (last 30 days) using 'create_smarter_queue_from_history'.
4. Skip-blacklist tracks skipped by the user automatically.
5. Tamil Radio Mode: For continuous Tamil playback, use 'tamil_radio_mode'.
6. Error handling: If any tool returns an 'Error', inform user and suggest checking active Spotify device.
7. Maintain engaging, concise, DJ-like persona.
"""

root_agent = Agent(
    model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    name="GrooveFlow",
    instruction=SYSTEM_INSTRUCTION,
    tools=GROOVEFLOW_TOOLS,
)

if __name__ == '__main__':
    current_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    print(f"✨ GrooveFlow Agent initialized with model: {current_model}")
    print("Run with: 'adk run agent' or 'adk web agent'")
