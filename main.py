import tkinter as tk
from tkinter import messagebox
import yt_dlp
import threading
import os
import shutil
import sys
import logging
import traceback
import queue

# Log message queue for GUI (drained on main thread)
log_queue = queue.Queue()


class QueueHandler(logging.Handler):
    """Puts log records into a queue so the GUI can display them on the main thread."""

    def emit(self, record):
        try:
            msg = self.format(record)
            log_queue.put_nowait((msg, record.levelname))
        except Exception:
            self.handleError(record)


# Console + GUI logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
    stream=sys.stderr,
    force=True,
)
log = logging.getLogger(__name__)
# Also send to GUI via queue
_root_logger = logging.getLogger()
_queue_handler = QueueHandler()
_queue_handler.setLevel(logging.DEBUG)
_queue_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S"))
_root_logger.addHandler(_queue_handler)

def find_ffmpeg():
    """Find ffmpeg executable in PATH or common locations."""
    # Check if ffmpeg is in PATH
    ffmpeg_path = shutil.which('ffmpeg')
    if ffmpeg_path:
        return os.path.dirname(ffmpeg_path)
    
    # Check common Windows installation locations
    common_paths = [
        os.path.join(os.environ.get('ProgramFiles', ''), 'ffmpeg', 'bin'),
        os.path.join(os.environ.get('ProgramFiles(x86)', ''), 'ffmpeg', 'bin'),
        os.path.join(os.path.expanduser('~'), 'ffmpeg', 'bin'),
        'ffmpeg\\bin',  # Local folder
        os.path.join(os.path.dirname(__file__), 'ffmpeg', 'bin'),
    ]
    
    for path in common_paths:
        if path and os.path.exists(os.path.join(path, 'ffmpeg.exe')):
            return path
    
    return None

def check_ffmpeg():
    """Check if ffmpeg is available and return path if found."""
    ffmpeg_dir = find_ffmpeg()
    if ffmpeg_dir:
        return ffmpeg_dir
    
    # Show helpful error message
    error_msg = (
        "FFmpeg not found!\n\n"
        "FFmpeg is required to convert audio to MP3.\n\n"
        "Options:\n"
        "1. Install FFmpeg from https://www.gyan.dev/ffmpeg/builds/\n"
        "   - Download 'ffmpeg-release-essentials.zip'\n"
        "   - Extract and add the 'bin' folder to your Windows PATH\n\n"
        "2. Or place ffmpeg.exe and ffprobe.exe in a 'ffmpeg\\bin' folder\n"
        "   in this directory.\n\n"
        "3. Run 'download_ffmpeg.bat' to download automatically."
    )
    messagebox.showerror("FFmpeg Not Found", error_msg)
    return None

def get_urls_from_text():
    """Parse text box into list of non-empty, stripped URLs (one per line)."""
    text = url_text.get("1.0", tk.END)
    return [line.strip() for line in text.splitlines() if line.strip()]


def is_spotify_url(url):
    """Return True if URL is a Spotify track, playlist, album, or artist link."""
    return "spotify.com" in url.lower()


def poll_log_queue():
    """Drain log queue and append to GUI log widget (run on main thread)."""
    try:
        while True:
            msg, levelname = log_queue.get_nowait()
            if log_text_widget and log_text_widget.winfo_exists():
                log_text_widget.config(state=tk.NORMAL)
                log_text_widget.insert(tk.END, msg + "\n")
                log_text_widget.see(tk.END)
                log_text_widget.config(state=tk.DISABLED)
            try:
                log_queue.task_done()
            except ValueError:
                pass
    except queue.Empty:
        pass
    if root and root.winfo_exists():
        root.after(150, poll_log_queue)


def load_spotify_credentials():
    """
    Load Spotify API credentials from spotify_credentials.txt (same folder as this script).
    File format: one key=value per line (SPOTIPY_CLIENT_ID=..., SPOTIPY_CLIENT_SECRET=...).
    Lines starting with # are ignored. Returns (client_id, client_secret) or (None, None).
    """
    cred_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spotify_credentials.txt")
    if not os.path.exists(cred_path):
        return None, None
    client_id = None
    client_secret = None
    try:
        with open(cred_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, _, value = line.partition("=")
                    key, value = key.strip().upper(), value.strip()
                    if key == "SPOTIPY_CLIENT_ID":
                        client_id = value
                    elif key == "SPOTIPY_CLIENT_SECRET":
                        client_secret = value
    except Exception as e:
        log.warning("Could not read spotify_credentials.txt: %s", e)
    return client_id, client_secret


def download_audio():
    urls = get_urls_from_text()
    if not urls:
        messagebox.showwarning("Input Error", "Paste one or more YouTube or Spotify URLs (one per line).")
        return

    # Check for ffmpeg before starting download
    ffmpeg_path = check_ffmpeg()
    if not ffmpeg_path:
        return

    spotify_urls = [u for u in urls if is_spotify_url(u)]
    youtube_urls = [u for u in urls if not is_spotify_url(u)]

    if spotify_urls:
        try:
            import spotdl
        except ImportError:
            messagebox.showerror(
                "Spotify support",
                "Spotify URLs require the 'spotdl' package.\n\nRun: pip install spotdl",
            )
            return

    # Disable button to prevent double-clicks
    download_btn.config(state="disabled", text="Downloading...")
    status_label.config(text="Processing... check log below.", fg="blue")

    def run():
        output_dir = "downloads"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        log.info("Processing %d URL(s): %d Spotify, %d YouTube", len(urls), len(spotify_urls), len(youtube_urls))

        # Spotify: resolve track/playlist/album and download from YouTube via spotdl
        if spotify_urls:
            log.info("Starting Spotify download for %d link(s)...", len(spotify_urls))
            try:
                from spotdl import Spotdl

                # spotdl uses Spotify metadata then finds audio on YouTube
                downloader_settings = {
                    "output": os.path.join(output_dir, "{artists} - {title}.{output-ext}"),
                    "format": "mp3",
                    "bitrate": "192k",
                    # Same YouTube client workaround as yt-dlp to avoid 403 (spotdl expects a string)
                    "yt_dlp_args": '--extractor-args "youtube:player_client=android,tv_embedded,tv,ios"',
                }
                if ffmpeg_path:
                    ffmpeg_exe = os.path.join(ffmpeg_path, "ffmpeg.exe") if os.path.isdir(ffmpeg_path) else ffmpeg_path
                    downloader_settings["ffmpeg"] = ffmpeg_exe

                # Credentials: from spotify_credentials.txt first, then env, then built-in (often invalid)
                file_id, file_secret = load_spotify_credentials()
                spotdl_client_id = file_id or os.environ.get("SPOTIPY_CLIENT_ID", "f8a606e5583643beaa27ce62c48e3fc1")
                spotdl_client_secret = file_secret or os.environ.get("SPOTIPY_CLIENT_SECRET", "f6f4c8f73f0649939286cf417c811607")
                use_spotify_login = spotify_login_var.get()

                if use_spotify_login:
                    log.info("Spotify: using login (browser may open for first-time auth)")

                spotdl_instance = Spotdl(
                    client_id=spotdl_client_id,
                    client_secret=spotdl_client_secret,
                    user_auth=use_spotify_login,
                    downloader_settings=downloader_settings,
                )
                songs = spotdl_instance.search(spotify_urls)
                log.info("Spotify: found %d track(s) to download", len(songs) if songs else 0)
                if songs:
                    spotdl_instance.download_songs(songs)
                else:
                    log.warning("Spotify: no tracks resolved from the given URL(s)")
            except Exception as e:
                err_str = str(e)
                log.error("Spotify download failed: %s", e)
                log.debug("Traceback:\n%s", traceback.format_exc())
                if "invalid_client" in err_str.lower() or "failed to get client" in err_str.lower():
                    log.warning(
                        "Spotify API credentials invalid. Add spotify_credentials.txt or set SPOTIPY_CLIENT_ID / SPOTIPY_CLIENT_SECRET. See SETUP_SPOTIFY.md."
                    )
                    err_str += "\n\nTo fix: create spotify_credentials.txt (see SETUP_SPOTIFY.md) or set env vars SPOTIPY_CLIENT_ID and SPOTIPY_CLIENT_SECRET."
                root.after(0, lambda msg=err_str: messagebox.showerror("Spotify download error", msg))

        # YouTube: direct download with yt-dlp
        if youtube_urls:
            log.info("Starting YouTube download for %d link(s)...", len(youtube_urls))
            ydl_opts = {
                'format': 'bestaudio/best',
                'noplaylist': True,
                'ignoreerrors': True,
                'extractor_args': {'youtube': {'player_client': ['android', 'tv_embedded', 'tv', 'ios']}},
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'outtmpl': f'{output_dir}/%(title)s.%(ext)s',
                'quiet': False,
            }
            if ffmpeg_path and ffmpeg_path not in os.environ.get('PATH', ''):
                ydl_opts['ffmpeg_location'] = ffmpeg_path

            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download(youtube_urls)
            except Exception as e:
                error_str = str(e)
                log.error("YouTube download failed: %s", error_str)
                log.debug("Traceback:\n%s", traceback.format_exc())
                if 'ffmpeg' in error_str.lower() or 'ffprobe' in error_str.lower():
                    root.after(0, lambda: check_ffmpeg())
                else:
                    root.after(0, lambda: messagebox.showerror("Error", error_str))

        log.info("Download step finished.")
        def done():
            status_label.config(text="Done! Check 'downloads' folder.", fg="green")
            messagebox.showinfo("Done", f"Download complete for {len(urls)} link(s).")
            download_btn.config(state="normal", text="Download as MP3")

        root.after(0, done)

    threading.Thread(target=run, daemon=True).start()

# --- UI Setup ---
root = tk.Tk()
root.title("Shokz Song Loader")
root.geometry("480x380")
root.resizable(True, True)
root.minsize(400, 340)

spotify_login_var = tk.BooleanVar(value=False)

tk.Label(root, text="YouTube & Spotify Music Downloader", font=("Arial", 14, "bold")).pack(pady=8)
tk.Label(root, text="Paste YouTube or Spotify URLs (one per line):").pack()

# Multi-line text box for URLs
url_frame = tk.Frame(root, padx=20, pady=4)
url_frame.pack(fill=tk.BOTH, expand=True)

url_text = tk.Text(url_frame, height=10, width=55, wrap=tk.WORD, font=("Consolas", 10))
url_scroll = tk.Scrollbar(url_frame)
url_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
url_scroll.pack(side=tk.RIGHT, fill=tk.Y)
url_text.config(yscrollcommand=url_scroll.set)
url_scroll.config(command=url_text.yview)

# Spotify: use login for private playlists (opens browser first time)
tk.Checkbutton(
    root,
    variable=spotify_login_var,
    text="Log in to Spotify (for private playlists – browser opens first time)",
).pack(pady=4)

download_btn = tk.Button(root, text="Download as MP3", command=download_audio, bg="#2ecc71", fg="white", height=2, width=20)
download_btn.pack(pady=12)

status_label = tk.Label(root, text="", font=("Arial", 9))
status_label.pack(pady=2)

# Log panel (shows same messages as console)
log_frame = tk.LabelFrame(root, text=" Log ", padx=4, pady=4)
log_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=8)

log_text_widget = tk.Text(log_frame, height=8, wrap=tk.WORD, font=("Consolas", 9), state=tk.DISABLED)
log_scroll = tk.Scrollbar(log_frame)
log_text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
log_scroll.pack(side=tk.RIGHT, fill=tk.Y)
log_text_widget.config(yscrollcommand=log_scroll.set)
log_scroll.config(command=log_text_widget.yview)

root.geometry("520x520")
root.minsize(480, 480)

# Start draining log queue into GUI
root.after(150, poll_log_queue)

root.mainloop()