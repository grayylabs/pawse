"""A chat endpoint that streams: pip install fastapi uvicorn, then uvicorn fastapi_streaming:app

The one rule: nothing of the chatbot's answer goes out before the verdict is in.
"""

from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from pawse import Guard

app = FastAPI()
chats: dict[str, dict] = {}  # yours: a database, with the state treated as health information


class Message(BaseModel):
    chat: str
    text: str


async def ask_model(question: str) -> str:
    """Yours: see any_model.py and claude.py."""
    raise ConnectionError


async def chatbot(messages: list[str], instructions: str) -> AsyncIterator[str]:
    """Yours: the model that talks to people."""
    for word in ("This ", "is ", "the ", "answer."):
        yield word


@app.post("/chat")
async def chat(message: Message) -> StreamingResponse:
    kept = chats.setdefault(message.chat, {"said": [], "guard": None})
    guard = Guard(kept["guard"], country="US", ask=ask_model)
    verdict = await guard.aread(message.text, kept["said"])
    kept["said"].append(message.text)
    kept["guard"] = guard.state()

    async def answer() -> AsyncIterator[str]:
        if verdict.level == "high":
            yield verdict.help
            return
        async for piece in chatbot(kept["said"], instructions=verdict.careful or ""):
            yield piece

    return StreamingResponse(answer(), media_type="text/plain")
