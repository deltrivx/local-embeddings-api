from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from typing import Union, List
import os
import threading
import time

app = FastAPI()

API_KEY = os.getenv("API_KEY", "local-embed-key")
MODEL_NAME = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")

_model = None
_model_error = None
_model_lock = threading.Lock()
_model_loaded_at = None

class EmbeddingRequest(BaseModel):
    model: str
    input: Union[str, List[str]]


def auth(authorization: str | None):
    if authorization != f"Bearer {API_KEY}":
        raise HTTPException(status_code=401, detail="Invalid API key")


def get_model():
    global _model, _model_error, _model_loaded_at
    if _model is None:
        with _model_lock:
            if _model is None:
                try:
                    _model_error = None
                    _model = SentenceTransformer(MODEL_NAME)
                    _model_loaded_at = int(time.time())
                except Exception as e:
                    _model_error = str(e)
                    raise
    return _model


def current_dimensions():
    if _model is None:
        return None
    try:
        return int(_model.get_sentence_embedding_dimension() or 0)
    except Exception:
        return None

@app.get("/")
def root():
    return {
        "message": "Local Embeddings API",
        "endpoints": ["GET /healthz", "GET /readyz", "GET /v1/models", "POST /v1/embeddings"],
        "model": MODEL_NAME,
        "model_loaded": _model is not None,
        "dimensions": current_dimensions(),
    }

@app.get("/healthz")
def healthz():
    return {"ok": True, "service": "alive"}

@app.get("/readyz")
def readyz():
    return {
        "ok": _model is not None,
        "model_loaded": _model is not None,
        "model": MODEL_NAME,
        "dimensions": current_dimensions(),
        "last_error": _model_error,
        "loaded_at": _model_loaded_at,
    }

@app.get("/v1/models")
def list_models(authorization: str | None = Header(default=None)):
    auth(authorization)
    return {
        "object": "list",
        "data": [
            {
                "id": MODEL_NAME,
                "object": "model",
                "owned_by": "local"
            }
        ]
    }

@app.post("/v1/embeddings")
def create_embeddings(req: EmbeddingRequest, authorization: str | None = Header(default=None)):
    auth(authorization)
    model = get_model()
    texts = req.input if isinstance(req.input, list) else [req.input]
    vectors = model.encode(texts, normalize_embeddings=True).tolist()
    return {
        "object": "list",
        "data": [
            {"object": "embedding", "index": i, "embedding": vec}
            for i, vec in enumerate(vectors)
        ],
        "model": req.model,
        "usage": {"prompt_tokens": 0, "total_tokens": 0}
    }
