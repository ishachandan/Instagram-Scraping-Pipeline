# Media Transcription Pipeline

A Python-based automated pipeline for downloading media from various platforms (YouTube, Instagram, etc.) and transcribing audio content using OpenAI's Whisper model.

## Features

- **Multi-platform support**: Downloads media from YouTube, Instagram, and other platforms supported by yt-dlp
- **Parallel processing**: Processes multiple links concurrently with configurable worker threads
- **Automatic transcription**: Uses OpenAI Whisper to transcribe audio content
- **Retry mechanism**: Built-in retry logic with exponential backoff for robust downloads
- **Progress tracking**: Maintains status and transcripts in CSV format
- **Organized output**: Separates raw downloads, processed files, and failed attempts

## Prerequisites

- Python 3.8+
- FFmpeg (required for audio processing)

### Installing FFmpeg

**Windows:**
```bash
# Using Chocolatey
choco install ffmpeg

# Or download from https://ffmpeg.org/download.html
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt update
sudo apt install ffmpeg
```

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/media-transcription-pipeline.git
cd media-transcription-pipeline
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. **Prepare your links file**: Create a `links.csv` file with a `link` column containing URLs to process:
```csv
link
https://www.youtube.com/watch?v=example1
https://www.instagram.com/p/example2/
```

2. **(Optional) Add cookies**: If downloading from platforms requiring authentication, place your `cookies.txt` file in the project root. You can export cookies using browser extensions like "Get cookies.txt".

3. **Run the pipeline**:
```bash
python pipeline.py
```

4. **Check results**: 
   - Transcripts will be added to `links.csv` in the `transcript` column
   - Processed media files are stored in `downloads/processed/`
   - Logs are available in `logs/pipeline.log`

## Configuration

Edit the configuration section in `pipeline.py`:

```python
MAX_WORKERS = 3          # Number of parallel processing workers
RETRY_YTDLP = 3         # Retry attempts for yt-dlp downloads
RETRY_INSTALOADER = 2   # Retry attempts for Instagram downloads
```

## Project Structure

```
.
├── pipeline.py           # Main pipeline script
├── requirements.txt      # Python dependencies
├── links.csv            # Input URLs and output results
├── cookies.txt          # (Optional) Browser cookies for authentication
├── downloads/
│   ├── raw/            # Temporary download location
│   ├── processed/      # Successfully processed media files
│   └── failed/         # Failed downloads
└── logs/
    └── pipeline.log    # Execution logs
```

## Status Codes

The pipeline tracks processing status in `links.csv`:

- `Success`: Media downloaded and transcribed successfully
- `DownloadFailed`: Unable to download media after retries
- `MediaNotFound`: Download succeeded but media file not found
- `TranscriptionFailed`: Download succeeded but transcription failed

## Troubleshooting

**Issue**: `yt-dlp` download fails
- **Solution**: Update yt-dlp: `pip install --upgrade yt-dlp`

**Issue**: Instagram downloads fail
- **Solution**: Add valid `cookies.txt` file with Instagram session cookies

**Issue**: Transcription is slow
- **Solution**: The pipeline uses Whisper's "base" model. You can change to "tiny" for faster processing or "large" for better accuracy in `load_model()` function

**Issue**: FFmpeg not found
- **Solution**: Ensure FFmpeg is installed and available in your system PATH

## License

MIT License - feel free to use this project for personal or commercial purposes.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- [OpenAI Whisper](https://github.com/openai/whisper) for speech recognition
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) for media downloads
- [Instaloader](https://github.com/instaloader/instaloader) for Instagram support
