# YouTube Transcript Scrapper

A Python CLI tool that pulls transcripts from every public video on a YouTube channel and saves each transcript as a text file.

## Features

- Resolves YouTube channel URLs from `/channel/`, `/@handle`, `/c/`, and `/user/` formats
- Fetches all public videos from the channel uploads playlist
- Downloads transcripts in preferred languages
- Skips videos with disabled, missing, or unavailable transcripts
- Saves transcripts as `.txt` files with safe filenames
- Writes execution logs to `transcript_puller.log`
- Prints a summary after each run

## Project Structure

```text
.
|-- app
|   |-- clients
|   |   |-- transcript_client.py
|   |   |-- youtube_client.py
|   |   `-- utilities
|   |       `-- filename.py
|   |-- configurations
|   |   |-- config_loader.py
|   |   `-- logger.py
|   |-- exceptions
|   |   |-- channel_resolution_error.py
|   |   `-- transcript_fetch_error.py
|   |-- models
|   |   |-- pull_summary.py
|   |   `-- video.py
|   |-- repositories
|   |   `-- file_repository.py
|   `-- services
|       `-- transcript_service.py
|-- main.py
|-- requirements.txt
`-- transcripts
```

## Requirements

- Python 3.9+
- YouTube Data API v3 key

## Installation

1. Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root:

```env
YOUTUBE_API_KEY=your_youtube_data_api_key
DEFAULT_LANGUAGES=en
OUTPUT_DIR=transcripts
WEBSHARE_PROXY_USERNAME=your_proxy_username
WEBSHARE_PROXY_PASSWORD=your_proxy_password
WEBSHARE_PROXY_LOCATIONS=us,de
```

### Variables

|          Variable          | Required |    Default    |                                Description                                           |
| -------------------------- | -------- | ------------- | ------------------------------------------------------------------------------------ |
| `YOUTUBE_API_KEY`          |    Yes   |      None     | YouTube Data API v3 key used to resolve channels and list videos                     |
| `DEFAULT_LANGUAGES`        |    No    |      `en`     | Comma-separated transcript language preferences                                      |
| `OUTPUT_DIR`               |    No    | `transcripts` | Directory where transcript files are saved                                           |
| `WEBSHARE_PROXY_USERNAME`  |    No    |      None     | Webshare proxy username used by `youtube-transcript-api`                             |
| `WEBSHARE_PROXY_PASSWORD`  |    No    |      None     | Webshare proxy password used by `youtube-transcript-api`                             |
| `WEBSHARE_PROXY_LOCATIONS` |    No    |      None     | Optional comma-separated country codes for proxy location filtering, such as `us,de` |

## Usage

Run the transcript puller with a YouTube channel URL:

```bash
python main.py --channel https://www.youtube.com/@GoogleDevelopers
```

Use specific transcript languages:

```bash
python main.py --channel https://www.youtube.com/@GoogleDevelopers --languages en ur hi
```

Supported channel URL formats:

```text
https://www.youtube.com/channel/CHANNEL_ID
https://www.youtube.com/@handle
https://www.youtube.com/c/customName
https://www.youtube.com/user/username
```

## Output

Each transcript is saved as:

```text
{safe_video_title}_{video_id}.txt
```

By default, files are written to:

```text
transcripts/
```

The CLI also prints a run summary:

```text
========== SUMMARY ==========
Total videos found : 100
Transcripts saved  : 85
Skipped videos     : 12
Failed videos      : 3
Output directory   : transcripts
Log file           : transcript_puller.log
```

## Logging

Logs are written to:

```text
transcript_puller.log
```

The log includes channel resolution, playlist fetching, transcript fetching, skipped videos, and unexpected failures.

## Working Around IP Blocks

`youtube-transcript-api` may raise an `IpBlocked` or `RequestBlocked` error when YouTube blocks transcript requests from the current IP address. This commonly happens when running too many requests or when running from cloud/VPS providers such as AWS, Google Cloud Platform, Azure, or similar hosting networks.

The recommended workaround is to use rotating residential proxies. This project supports optional Webshare proxy credentials through environment variables:

```env
WEBSHARE_PROXY_USERNAME=your_proxy_username
WEBSHARE_PROXY_PASSWORD=your_proxy_password
WEBSHARE_PROXY_LOCATIONS=us,de
```

`WEBSHARE_PROXY_LOCATIONS` is optional. If it is not set, the proxy provider chooses the available rotating residential proxy location.

Other practical options:

- Run the script from a normal residential/local internet connection instead of a cloud server.
- Reduce request volume and add delays between large transcript pulls.
- Use Webshare residential proxies, not static proxy server IPs, for more reliable bulk transcript fetching.

## How It Works

1. `main.py` parses CLI arguments and loads configuration from `.env`.
2. `YouTubeClient` resolves the channel URL and fetches the uploads playlist.
3. `YouTubeClient` collects all public videos from that playlist.
4. `TranscriptClient` requests transcripts for each video.
5. `FileRepository` saves each transcript to the configured output directory.
6. `TranscriptService` tracks saved, skipped, and failed videos.

## Notes

- Private and deleted videos are ignored.
- Videos without available transcripts are skipped, not treated as fatal failures.
- The YouTube Data API key is required even though transcripts are fetched through `youtube-transcript-api`.
- Keep `.env`, transcript outputs, and log files out of version control if they contain private data.
