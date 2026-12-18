# Timestamped Lecture Q&A Assistant

A FastAPI service that fetches available YouTube captions, finds transcript segments related to a question, and optionally generates a grounded answer with timestamped sources.

## Features
- Fetch captions by YouTube video ID using youtube-transcript-api.
- Rank transcript segments against a question.
- Optional OpenAI answer generation based only on matched excerpts.
- Return timestamped source segments and health status.
- Interactive API docs at /docs.

## Setup
Python 3.10+ and pip. OpenAI key is optional; without it, the API returns relevant excerpts.

```bash
git clone https://github.com/Sagnik194/timestamped-lecture-qa-assistant.git
cd timestamped-lecture-qa-assistant
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Copy .env.example to .env and add OPENAI_API_KEY to enable generated answers.

## API quick start
1. POST /ingest with {"video_id":"VIDEO_ID"} to fetch and index captions.
2. POST /ask/VIDEO_ID with {"question":"What is gradient descent?","top_k":5}.
3. GET /health to check service status.

The index is held in memory and resets when the server restarts. Captions must be available for the video. The application does not download video content. Review answers and citations before relying on them.

## Source note
Fresh implementation inspired by the lecture transcript Q&A concept in the referenced Padho with Pratyush project; no source code was copied.
