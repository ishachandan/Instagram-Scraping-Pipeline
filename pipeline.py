import os
import pandas as pd
import subprocess
import whisper
import instaloader
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

# ========================
# CONFIG
# ========================
MAX_WORKERS = 3          # parallel processing workers
RETRY_YTDLP = 3
RETRY_INSTALOADER = 2

OUTPUT_DIR = "downloads"
RAW_DIR = os.path.join(OUTPUT_DIR, "raw")
PROCESSED_DIR = os.path.join(OUTPUT_DIR, "processed")
FAILED_DIR = os.path.join(OUTPUT_DIR, "failed")
LOG_DIR = "logs"

os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(FAILED_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# ========================
# LOGGING
# ========================
logging.basicConfig(
    filename=os.path.join(LOG_DIR, "pipeline.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def log(msg):
    print(msg)
    logging.info(msg)


# ========================
# MODEL (per worker load)
# ========================
def load_model():
    return whisper.load_model("base")


# ========================
# HELPERS
# ========================
def retry(func, attempts, delay=2):
    for attempt in range(1, attempts + 1):
        log(f"Attempt {attempt}/{attempts}")
        if func():
            return True
        time.sleep(delay)
        delay *= 2
    return False


def extract_media_file():
    files = [
        os.path.join(RAW_DIR, f)
        for f in os.listdir(RAW_DIR)
        if f.endswith((".mp3", ".m4a", ".wav", ".mp4", ".webm", ".mov", ".mkv"))
    ]
    if not files:
        return None
    return max(files, key=os.path.getctime)


# ========================
# DOWNLOADERS
# ========================
def download_with_ytdlp(url):
    output_path = os.path.join(RAW_DIR, "%(id)s.%(ext)s")
    cmd = [
        "yt-dlp",
        url,
        "--cookies", "cookies.txt",
        "-x",
        "--audio-format", "mp3",
        "-o", output_path,
        "-v"
    ]
    result = subprocess.run(cmd)
    return result.returncode == 0


def download_with_instaloader(url):
    loader = instaloader.Instaloader(download_videos=True, save_metadata=False)
    try:
        shortcode = url.split("/")[-2]
        post = instaloader.Post.from_shortcode(loader.context, shortcode)
        loader.download_post(post, RAW_DIR)
        return True
    except Exception as e:
        log(f"Instaloader failed: {e}")
        return False


# ========================
# TRANSCRIBE
# ========================
def transcribe(audio_file, model):
    result = model.transcribe(audio_file)
    return result["text"]


# ========================
# PROCESS ONE LINK
# ========================
def process_row(idx, url):
    start = time.time()
    log(f"\n---- Processing: {url}")

    df = pd.read_csv("links.csv")

    if df.loc[idx, "status"] == "Success":
        log("Already processed. Skipping.")
        return

    success = retry(lambda: download_with_ytdlp(url), RETRY_YTDLP)

    if not success:
        log("YTDLP failed → fallback Instaloader")
        success = retry(lambda: download_with_instaloader(url), RETRY_INSTALOADER)

    if not success:
        df.loc[idx, "status"] = "DownloadFailed"
        df.to_csv("links.csv", index=False)
        return

    media = extract_media_file()
    if not media:
        df.loc[idx, "status"] = "MediaNotFound"
        df.to_csv("links.csv", index=False)
        return

    try:
        model = load_model()
        text = transcribe(media, model)
        df.loc[idx, "status"] = "Success"
        df.loc[idx, "transcript"] = text

        new_path = os.path.join(PROCESSED_DIR, os.path.basename(media))
        os.rename(media, new_path)

    except Exception as e:
        df.loc[idx, "status"] = "TranscriptionFailed"
        log(str(e))

    df.to_csv("links.csv", index=False)

    elapsed = round(time.time() - start, 2)
    log(f"Completed {url} in {elapsed}s")


# ========================
# MAIN
# ========================
def process_pipeline():
    pipeline_start = time.time()
    df = pd.read_csv("links.csv")

    if "status" not in df.columns:
        df["status"] = ""
    if "transcript" not in df.columns:
        df["transcript"] = ""

    df.to_csv("links.csv", index=False)

    tasks = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        for i in range(len(df)):
            url = df.loc[i, "link"]
            tasks.append(executor.submit(process_row, i, url))

        for task in as_completed(tasks):
            pass

    total = round(time.time() - pipeline_start, 2)
    log(f"\nPIPELINE COMPLETE in {total}s")
    print(f"\nDONE in {total}s")


process_pipeline()
