# Contributing

Thank you. Four things matter more here than in most projects.

1. **Never add a real person's words.** Not from your app, a forum or a chat, not even with the name
   taken out. Write a new message that shows the same problem.
2. **No methods.** No amounts, products, places or steps, in code, tests, issues or examples.
3. **Every change to what is caught needs both sides:** a message that is now judged right, and a
   near one that must not change. Add them to `tests/cases/written.txt` (`+` danger, `-` not).
4. **Helpline details come from the service's own page,** or a government's, with its address and the
   day you read it. Never from memory or an AI model.

```bash
pip install -e ".[dev]"
ruff check . && ruff format . && mypy && pytest -q
python benchmark/run.py
```

Report the benchmark before and after. Do not tune a rule on the benchmark's own messages: it would
stop measuring anything. If you work in suicide prevention or have lived experience, your view on the
help messages (`src/pawse/messages.py`) is worth more to us than code.

Please look after yourself. Reading these messages for long is hard; take breaks, and if something
stays with you, <https://findahelpline.com> is for you too.
