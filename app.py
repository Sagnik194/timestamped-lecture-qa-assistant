import os
import re
from typing import Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from youtube_transcript_api import YouTubeTranscriptApi

app = FastAPI(title="Timestamped Lecture Q&A Assistant", version="1.0.0")

class IngestRequest(BaseModel):
    video_id: str = Field(min_length=6, max_length=20)

class AskRequest(BaseModel):
    question: str
    top_k: int = Field(default=5, ge=1, le=10)

transcripts: dict[str, list[dict[str, Any]]] = {}

def terms(text: str) -> set[str]:
    return {w.lower() for w in re.findall(r"[\w']+", text) if len(w) > 2}

@app.get("/health")
def health():
    return {"status": "ok", "videos_indexed": len(transcripts)}

@app.post("/ingest")
def ingest(req: IngestRequest):
    try:
        fetched = YouTubeTranscriptApi().fetch(req.video_id)
        rows = [{"text": x.text, "start": float(x.start), "duration": float(x.duration)} for x in fetched]
    except Exception as exc:
        raise HTTPException(400, f"Could not fetch captions: {exc}")
    if not rows:
        raise HTTPException(404, "No transcript was returned")
    transcripts[req.video_id] = rows
    return {"video_id": req.video_id, "segments": len(rows)}

def stamp(seconds: float) -> str:
    n = int(seconds); return f"{n // 3600:02}:{(n % 3600) // 60:02}:{n % 60:02}"

@app.post("/ask/{video_id}")
def ask(video_id: str, req: AskRequest):
    rows = transcripts.get(video_id)
    if not rows: raise HTTPException(404, "Video is not indexed; call /ingest first")
    q = terms(req.question)
    ranked = sorted(rows, key=lambda x: len(q & terms(x["text"])), reverse=True)
    hits = [x for x in ranked if q & terms(x["text"])][:req.top_k]
    if not hits: hits = ranked[:req.top_k]
    context = "\n".join(f"[{stamp(x['start'])}] {x['text']}" for x in hits)
    answer = ""
    key = os.getenv("OPENAI_API_KEY")
    if key:
        try:
            from openai import OpenAI
            response = OpenAI(api_key=key).chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0.2,
                messages=[{"role":"system","content":"Answer only from the transcript excerpts. If they do not contain the answer, say so. Cite timestamps in [HH:MM:SS] format."},
                          {"role":"user","content":f"Question: {req.question}\nTranscript excerpts:\n{context}"}])
            answer = response.choices[0].message.content or ""
        except Exception as exc:
            answer = f"LLM unavailable ({exc}); relevant transcript excerpts are listed below."
    else: answer = "Add OPENAI_API_KEY to enable a generated answer. Relevant transcript excerpts are listed below."
    return {"video_id": video_id, "question": req.question, "answer": answer,
            "sources": [{"timestamp": stamp(x["start"]), "seconds": x["start"], "text": x["text"]} for x in hits]}
