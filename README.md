# 🎵 GrooveFlow - AI Spotify Agent

**GrooveFlow** is a terminal-based AI agent that controls Spotify playback using natural language. Built with **Google Gemini 2.5**, **Google Agent Development Kit (ADK)**, and the **Model Context Protocol (MCP)**, it bridges the gap between complex user intent and the Spotify Web API.

## 🚀 Features

* **Natural Language Control:** "Play some calm Tamil music" or "Add Anbil Avan to queue."
* **Smart Curation:** Uses Gemini to map abstract moods (e.g., "soothing", "workout") to specific Spotify metadata tags and genres.
* **Robust Playback:** Features a custom **Manual Device ID Override** to solve the persistent "Device Not Found" / 404 errors common with the Spotify Web API.
* **Context Aware:** Can handle follow-up requests and maintain conversation state.

## 🛠️ Tech Stack

* **AI Model:** Google Gemini 2.5 Flash
* **Framework:** Google Agent Development Kit (ADK)
* **Protocol:** Model Context Protocol (MCP) Client
* **API:** Spotify Web API (via `spotipy`)
* **Language:** Python 3.10+

## 📋 Prerequisites

* Python 3.10 or higher.
* A **Spotify Premium** account (required for API playback control).
* A Google Cloud Project with the **Gemini API** enabled.
* A Spotify Developer App (for Client ID/Secret).

## ⚙️ Installation

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/yokesh-mp/GrooveFlow.git](https://github.com/yokesh-mp/GrooveFlow.git)
    cd GrooveFlow
    ```

2.  **Set up a Virtual Environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configuration:**
    Create a `.env` file in the root directory and add your keys:
    ```env
    GEMINI_API_KEY="your_google_ai_key"
    SPOTIPY_CLIENT_ID="your_spotify_client_id"
    SPOTIPY_CLIENT_SECRET="your_spotify_client_secret"
    SPOTIPY_REDIRECT_URI="[http://127.0.0.1:8888/callback](http://127.0.0.1:8888/callback)"
    GEMINI_MODEL="gemini-2.5-flash"
    # Essential for reliable playback:
    SPOTIFY_DEVICE_ID="your_device_id_here"
    ```

## 🏃 Usage

1.  **Authenticate:**
    Run the auth script once to generate your token cache:
    ```bash
    python spotify_auth.py
    ```

2.  **Run the Agent:**
    ```bash
    python -m google.adk.cli run agent
    ```

3.  **Example Commands:**
    * *"Play Anbil Avan"*
    * *"I want to listen to something calm and soothing"*
    * *"Add this to my queue"*

## 🔧 Troubleshooting: "Device Not Found"

If the agent fails to play music after curating a list, it is likely due to Spotify's device dormancy.
1.  Open your Spotify Web Player or Desktop App.
2.  Play a song manually for 1 second and pause.
3.  Ensure your `SPOTIFY_DEVICE_ID` in `.env` matches this active device.

## 👤 Author

**Yokesh MP**
* [GitHub](https://github.com/yokesh-mp)
* [LinkedIn](https://www.linkedin.com/in/yokesh-mp)

---
*Built for the GenAI era.*
