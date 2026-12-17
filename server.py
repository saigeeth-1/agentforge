"""Web app:  py server.py  then open http://127.0.0.1:8000"""
from pathlib import Path

import ollama
import uvicorn
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from starlette.middleware.trustedhost import TrustedHostMiddleware

import agents
import runner

app = FastAPI()
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


def own_page(x_agentforge: str = Header(None)):
    """Stops other websites from calling these endpoints."""
    if x_agentforge != "1":
        raise HTTPException(403, "Forbidden")


class Job(BaseModel):
    task: str
    tests: str = ""
    code: str = ""
    feedback: str = ""
    attempts: int = 0
    model: str = ""


@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "web" / "index.html")


@app.get("/models", dependencies=[Depends(own_page)])
def models():
    try:
        return [m.model for m in ollama.list().models]
    except ConnectionError:
        raise HTTPException(503, "Ollama is not running. Open it from the Start menu, then reload.")


@app.post("/generate", dependencies=[Depends(own_page)])
def generate(job: Job):
    state = job.model_dump()
    try:
        state["context"] = agents.retrieve(state)["context"]
        state.update(agents.plan(state))
        if not state["tests"].strip():
            state["tests"] = agents.write_tests(state)
        if state["feedback"]:
            state.update(agents.review(state))
        state.update(agents.code(state))
    except ConnectionError:
        raise HTTPException(503, "Ollama is not running. Open it from the Start menu.")
    except ollama.ResponseError as error:
        raise HTTPException(502, f"Model error: {error}")
    return state


@app.post("/run", dependencies=[Depends(own_page)])
def run(job: Job):
    passed, output = runner.run_tests(job.code, job.tests)
    return {"passed": passed, "output": output}


if __name__ == "__main__":
    print("Open http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
