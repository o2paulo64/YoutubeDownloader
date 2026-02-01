# Spotify setup (for playlists & private content)

**If the Spotify Developer Dashboard says “New integrations are currently on hold”:**  
You cannot create a new app or get credentials until Spotify enables new integrations again. Use the app with **YouTube links only** until then, and check https://developer.spotify.com/dashboard periodically.

---

You need **two things** for Spotify links to work:

1. **App credentials** (Client ID + Secret) – required for any Spotify link.
2. **Optional: log in to Spotify** – only if you use **private** playlists (e.g. “Liked Songs”, unshared playlists).

You do **not** need to log in for **public** playlists/tracks.

---

## 1. Get Client ID and Client Secret (one-time)

These come from a free “app” you create on Spotify’s developer site. No payment, no login to the app itself – just register the app and copy two values.

### Steps

1. **Open the Spotify Developer Dashboard**  
   https://developer.spotify.com/dashboard  

2. **Log in** with any Spotify account (the one you use for music is fine).

3. **Create an app**
   - Click **“Create app”**.
   - **App name:** e.g. `My Music Downloader`.
   - **App description:** optional (e.g. `Local music downloader`).
   - **Redirect URI:** put  
     `http://localhost:8080/callback`  
     (or leave as suggested if the form has a default).
   - Check the box that you’ve read the terms, then **Create**.

4. **Copy your credentials**
   - Open your new app in the dashboard.
   - You’ll see **Client ID** and **Client secret** (click “Show client secret” if needed).
   - Keep this page open or copy both values somewhere safe.

---

## 2. Add credentials to the app (text file)

Put them in a file so the downloader can use them **without** setting environment variables.

1. In the **same folder** as `main.py` and `run_downloader.bat`, create a file named:
   ```text
   spotify_credentials.txt
   ```

2. Put these two lines in it (use your real values from the dashboard):
   ```text
   SPOTIPY_CLIENT_ID=your_client_id_here
   SPOTIPY_CLIENT_SECRET=your_client_secret_here
   ```

3. Save the file.  
   **Security:** Don’t share this file or upload it to the internet. Add `spotify_credentials.txt` to `.gitignore` if you use git.

You can use `spotify_credentials.txt.example` as a template: copy it to `spotify_credentials.txt` and replace the placeholders.

---

## 3. Private playlists (Liked Songs, your own playlists)

- **Public links** (shared playlist/track/album URLs):  
  No login needed. Just add `spotify_credentials.txt` as above and paste the link.

- **Private content** (e.g. “Liked Songs”, playlists only you can see):  
  1. Add `spotify_credentials.txt` as in step 2.  
  2. In the app, check **“Log in to Spotify (for private playlists – browser opens first time)”**.  
  3. Click **Download**. The first time you use it, a **browser window** will open and ask you to log in to Spotify and approve the app.  
  4. After that, the app can access your private playlists; you usually won’t need to log in again unless the token expires.

---

## Summary

| What you want              | What you need                                      |
|---------------------------|----------------------------------------------------|
| Public Spotify links      | `spotify_credentials.txt` with Client ID + Secret |
| Private playlists / Liked | Same file + check “Log in to Spotify” in the app  |

**File location:** same folder as `main.py`  
**File name:** `spotify_credentials.txt`  
**Format:**
```text
SPOTIPY_CLIENT_ID=your_client_id
SPOTIPY_CLIENT_SECRET=your_client_secret
```

For more detail on the dashboard: https://developer.spotify.com/dashboard
