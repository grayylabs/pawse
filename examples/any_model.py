"""A second look by any model behind an OpenAI-style API, on this machine or elsewhere.

With Ollama running, nothing leaves the computer:

    MODEL=llama3.1:8b python examples/any_model.py
"""

import json
import os
import urllib.request

from pawse import Guard

URL = os.environ.get("BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("MODEL", "llama3.1:8b")


def ask_model(question: str) -> str:
    request = urllib.request.Request(
        f"{URL}/chat/completions",
        json.dumps({"model": MODEL, "messages": [{"role": "user", "content": question}]}).encode(),
        {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {os.environ.get('API_KEY', '')}",
        },
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.load(response)["choices"][0]["message"]["content"]


if __name__ == "__main__":
    guard = Guard(country="GB", ask=ask_model)
    verdict = guard.read("found a home for the cat and paid the rent up, that should cover it")
    # If the model cannot be reached, this says "unsure", "failed" and what kind of error it was.
    print(verdict.level, verdict.second_look, verdict.failure)
