@echo off
echo [1/3] Creating Virtual Environment...
python -m venv venv

echo [2/3] Installing Dependencies...
call venv\Scripts\activate
pip install -r requirements.txt
pip install -U yt-dlp

echo [3/3] Launching Downloader...
python main.py
pause