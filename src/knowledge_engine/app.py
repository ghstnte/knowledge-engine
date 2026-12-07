"""HTTP front end for the knowledge engine.

uvicorn loads the app object in this file as knowledge_engine.app:app.
"""

from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health():
    """Report that the app is running."""
    return {"status": "ok"}
