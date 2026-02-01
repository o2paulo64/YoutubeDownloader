# YouTube & Spotify Music Downloader (Shokz Song Loader)

Download audio from **YouTube** and **Spotify** links as MP3 files. Paste one or more URLs (one per line), optionally log in to Spotify for private playlists, and use the on-screen log to debug issues.

---

## What it does

- **YouTube:** Paste video or playlist URLs → downloads audio as MP3 (single-video links download only that video, not the whole playlist).
- **Spotify:** Paste track, playlist, album, or artist URLs → looks up the songs on Spotify and downloads matching audio from YouTube as MP3. For **private** playlists (e.g. Liked Songs), you can enable “Log in to Spotify” (browser opens once).
- **Multiple links:** One URL per line; you can mix YouTube and Spotify in the same list.
- **Log panel:** The same messages that appear in the console are shown in the “Log” area at the bottom of the window for easier debugging.

---

## Prerequisites

1. **Python** (3.8+) installed and on your PATH.  
   Check: open Command Prompt and run `python --version`.

2. **FFmpeg** – required for MP3 conversion.  
   - **Easiest:** Run `download_ffmpeg.bat` once; it downloads FFmpeg into a `ffmpeg\bin` folder here.  
   - **Manual:** Download from https://www.gyan.dev/ffmpeg/builds/ and add the **bin** folder to your Windows PATH.  
   - **Local:** Put `ffmpeg.exe` and `ffprobe.exe` in a folder named `ffmpeg\bin` in this project folder.

3. **Spotify (optional):** Only if you use Spotify links.  
   - See **SETUP_SPOTIFY.md** for getting Client ID and Secret and using private playlists.  
   - If the Spotify Developer Dashboard says “New integrations are currently on hold,” you cannot create a new app yet; use **YouTube links only** until that changes.

---

## Files in this folder

| File | Purpose |
|------|--------|
| `main.py` | Main app (GUI + download logic) |
| `requirements.txt` | Python dependencies (yt-dlp, spotdl) |
| `run_downloader.bat` | Creates venv, installs deps, runs the app – **double-click this to run** |
| `download_ffmpeg.bat` | One-time: downloads FFmpeg into `ffmpeg\bin` |
| `SETUP_SPOTIFY.md` | How to get Spotify Client ID/Secret and use private playlists |
| `spotify_credentials.txt.example` | Template for Spotify credentials – copy to `spotify_credentials.txt` and fill in |
| `readme.md` | This file |

After first run, a `venv` folder (Python virtual environment) and a `downloads` folder (saved MP3s) will appear.

---

## Setup (first-time users)

### Step 1: Get the project files

Ensure all files above are in **one folder** (e.g. `YoutubeDownloader`). No need to move anything if you already have the project there.

### Step 2: Install FFmpeg (required)

- **Option A:** Double-click `download_ffmpeg.bat` and wait until it finishes. FFmpeg will be in `ffmpeg\bin` in this folder.  
- **Option B:** Install FFmpeg system-wide and add its **bin** folder to your PATH (see Prerequisites).

If FFmpeg is missing, the app will show an error and tell you how to fix it.

### Step 3: Run the app

Double-click **`run_downloader.bat`**.

- The first time it runs, it will create a virtual environment (`venv`) and install dependencies (yt-dlp, spotdl). This can take a minute.
- The app window will open. Paste YouTube (or Spotify) URLs in the text box, one per line, then click **Download as MP3**.
- Check the **Log** panel at the bottom for progress and any errors; the same lines also appear in the console window.

### Step 4: Spotify (optional – only if you use Spotify links)

- **Public Spotify links only:** You need Spotify **app** credentials (Client ID + Client Secret). See **SETUP_SPOTIFY.md**. Create `spotify_credentials.txt` in this folder with:
  ```
  SPOTIPY_CLIENT_ID=your_client_id
  SPOTIPY_CLIENT_SECRET=your_client_secret
  ```
  Use `spotify_credentials.txt.example` as a template.

- **Private playlists (e.g. Liked Songs):** Same file as above, and in the app check **“Log in to Spotify (for private playlists – browser opens first time)”**. The first time you download, a browser window will open so you can log in and approve the app.

- **If Spotify says “New integrations are currently on hold”:** You cannot create a new app or get credentials until Spotify enables it again. Use **YouTube links only** until then.

---

## How to use

1. Run **`run_downloader.bat`** (keep the console window open – that’s where yt-dlp/spotdl progress also appears).
2. In the app, paste **one or more URLs**, one per line (YouTube and/or Spotify).
3. For **private** Spotify playlists, check **“Log in to Spotify (for private playlists – browser opens first time)”**.
4. Click **Download as MP3**.
5. Watch the **Log** panel at the bottom (and the console) for progress and errors.
6. MP3s are saved in the **`downloads`** folder.

---

## Limitations

- **No direct Spotify streaming:** The app does not download from Spotify’s servers. For Spotify links it uses Spotify only to get song names/artists, then finds and downloads audio from **YouTube**. Quality and availability depend on what’s on YouTube.
- **YouTube restrictions:** Some videos may be unavailable (region-locked, private, deleted). The app skips those and continues with the rest when possible.
- **Spotify API:** Spotify links require valid Client ID and Secret. If Spotify has paused “new integrations,” you cannot create a new app and must use YouTube links only.
- **Single video vs playlist:** For a **single-video** YouTube URL (e.g. `youtube.com/watch?v=...`), only that video is downloaded even if it’s part of a playlist. For a **playlist** URL, the whole playlist is downloaded.
- **Legal / ToS:** You are responsible for respecting copyright and the terms of service of YouTube and Spotify.

---

## Common errors and issues

### “FFmpeg not found” / “ffprobe and ffmpeg not found”

- **Cause:** FFmpeg is not installed or not on your PATH.
- **Fix:** Run `download_ffmpeg.bat` so FFmpeg is installed in `ffmpeg\bin`, or install FFmpeg yourself and add its **bin** folder to your Windows PATH.

### “invalid_client” / “Failed to get client” (Spotify)

- **Cause:** Spotify credentials are missing or wrong (e.g. wrong or revoked Client ID/Secret).
- **Fix:** Create `spotify_credentials.txt` in this folder with your **own** Client ID and Secret from https://developer.spotify.com/dashboard (see SETUP_SPOTIFY.md). If the dashboard says “New integrations are currently on hold,” you cannot create a new app yet – use YouTube links only.

### “HTTP Error 403: Forbidden” (YouTube)

- **Cause:** YouTube sometimes blocks certain clients; the app uses alternate clients to reduce this.
- **Fix:** Keep yt-dlp up to date (run `run_downloader.bat` again; it runs `pip install -U yt-dlp`). If it still happens, try again later or try a different video.

### “No tracks resolved” / Spotify link does nothing

- **Cause:** Invalid or private Spotify URL, or no credentials / invalid_client.
- **Fix:** For private playlists, check “Log in to Spotify” and complete the browser login. Ensure `spotify_credentials.txt` exists and has the correct Client ID and Secret.

### Download button stays on “Downloading…” or nothing happens

- **Cause:** An error may have occurred in a background thread.
- **Fix:** Check the **Log** panel at the bottom of the app and the **console window** for error messages (e.g. FFmpeg, 403, invalid_client). Fix the issue indicated there and try again.

### Where is the log?

- **In the app:** Scroll to the bottom of the window; the **“Log”** section shows the same messages as the console (timestamps and [INFO]/[WARNING]/[ERROR]).
- **In the console:** If you ran `run_downloader.bat`, the same log lines (and yt-dlp/spotdl output) appear in the black console window. Keep it open for full debugging.

---

## Transfer to Shokz (e.g. OpenSwim Pro)

1. Connect your Shokz device via USB.
2. Copy MP3 files from the **`downloads`** folder to the device’s drive (e.g. “SWIM PRO”).

---

## Quick reference

| I want to… | Do this |
|------------|--------|
| Run the app | Double-click `run_downloader.bat` |
| Download YouTube | Paste YouTube URL(s), one per line, click Download |
| Download Spotify playlist (public) | Add `spotify_credentials.txt` (see SETUP_SPOTIFY.md), paste Spotify URL(s), click Download |
| Download private Spotify (e.g. Liked Songs) | Same as above + check “Log in to Spotify,” approve in browser first time |
| See what went wrong | Check the **Log** panel in the app and the console window |
| Fix FFmpeg error | Run `download_ffmpeg.bat` or install FFmpeg and add bin to PATH |
| Fix Spotify “invalid_client” | Create `spotify_credentials.txt` with your Client ID/Secret from developer.spotify.com |
