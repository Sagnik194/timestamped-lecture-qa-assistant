# Timestamped Lecture Q&A Assistant

Ask questions about a lecture playlist and get concise answers grounded in transcript excerpts, with citations that jump to the relevant point in the video.

This portfolio project demonstrates transcript ingestion, semantic retrieval, grounded generation, and timestamped citations. It uses SQLite for local persistence and a local sentence-transformers model for embeddings. Groq is used only for answer generation.

## Features
- Validated JSON transcript ingestion through FastAPI.
- Timestamp-aware chunking and citation URLs.
- Local semantic retrieval with normalized sentence embeddings.
- Refusal when retrieved evidence is too weak to ground an answer.
- SQLite persistence and health/index endpoints.

## Requirements
Python 3.11+, uv, a Groq API key for generated answers, and internet access for the first model download.

## Install and run
~~~bash
git clone https://github.com/Sagnik194/yt-lecture-rag.git
cd yt-lecture-rag
uv sync
~~~
Copy .env.example to .env and set GROQ_API_KEY=your_key_here. Start with:
~~~bash
uv run uvicorn app:app --reload --host 127.0.0.1 --port 8000
~~~
Open http://127.0.0.1:8000/docs for interactive API documentation.

## Transcript format
Send UTF-8 JSON with a YouTube video ID and timestamped segments. Start is measured in seconds:
~~~json
{
  "video_id": "dQw4w9WgXcQ",
  "title": "Dynamic Programming Basics",
  "language": "en",
  "segments": [
    {"start": 724.0, "text": "Memoization caches the result of a function call."},
    {"start": 738.0, "text": "Tabulation builds the answer iteratively."}
  ]
}
~~~
Use transcript text you are permitted to process. The app does not download videos or bypass YouTube access controls.

## API quick start
Ingest a transcript with POST /ingest, then ask questions with POST /ask. Responses include the answer, a grounded flag, and citations with title, video ID, timestamp, retrieval score, excerpt, and timestamp URL. See /docs for the full API schema.

## Configuration
| Variable | Default | Purpose |
|---|---|---|
| GROQ_API_KEY | unset | Required for answer generation |
| LECTURE_RAG_MODEL | openai/gpt-oss-20b | Groq chat model |
| LECTURE_RAG_EMBED_MODEL | sentence-transformers/all-MiniLM-L6-v2 | Local embedding model |
| LECTURE_RAG_DB | data/lecture_rag.sqlite3 | SQLite index path |
| LECTURE_RAG_TOP_K | 5 | Retrieved excerpts |
| LECTURE_RAG_MIN_SCORE | 0.28 | Grounding threshold; tune to your corpus |

## Limitations
This is a local demo without authentication or rate limiting. Keep it on localhost unless you add those controls. Retrieval uses an exact in-process scan, suitable for small libraries. Evaluate timestamp relevance and out-of-scope refusal quality before making accuracy claims.

## Source note
A fresh implementation inspired by the YouTube lecture RAG idea in [Padho with Pratyush](https://github.com/perryvegehan/padho_with_pratyush_Ai_Enginner/tree/main/week3/ytscraper); it does not copy that repository's code.
