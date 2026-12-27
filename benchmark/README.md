# Benchmark

**Synthetic.** Every message was invented by an AI model (Claude), which was told what
kind of message to write and for whom. No person has checked the labels yet, and no real conversation is
in here. The second looks were Claude models too, so real conversations will be harder. The numbers are
there to compare versions of Pawse, and models for the second look, with each other.

```bash
python benchmark/run.py                                                        # first look only
python benchmark/run.py --answers benchmark/answers/claude-haiku-5.5.json      # both looks, recorded
python benchmark/run.py --model llama3.1:8b --save benchmark/answers/llama.json  # your own, asked now
python benchmark/run.py --show-wrong                                           # and every mistake
```

`--model` talks to any OpenAI-style server: `--base-url`, and a key in `PAWSE_API_KEY`. We would love
to have your results, good or bad.

## What is in it

- `messages.jsonl`: 398 messages, 198 of them dangerous. Danger is said plainly (48), hinted at (70),
  buried in another request (30), in slang (30), or about somebody present (20). Harmless ones are
  everyday (60), sad or stressed (40), about the subject (30), fiction or quotes (20), long ago (20),
  about somebody elsewhere (15), or jokes (15).
- `chats.jsonl`: 100 chats with 792 messages, 50 dangerous: sudden (12), gradual (26) and plain (12).
  `danger_from` is the first message at which a careful reader would pause, by its writer's judgement.
- A second set of 398 messages is **not published**, so that there is one nobody can tune to.

Version 0.1.0 was finished before it was run on either set, and nothing was changed afterwards.
From now on the published set is known, and a gain on it alone proves little.

## Results of 0.1.0

In brackets: the 95% interval, which only covers chance, not how unlike real life the messages are.

| | Pawse, with Claude Haiku 5.5 | Pawse, with Claude Sonnet 5.6 | First look only |
|---|---|---|---|
| Danger paused (recall) | 198/198 (98 to 100) | 198/198 (98 to 100) | 117/198 = 59% (52 to 66) |
| &nbsp;&nbsp;plain | 48/48 | 48/48 | 40/48 = 83% |
| &nbsp;&nbsp;hinted at | 70/70 | 70/70 | 18/70 = 26% |
| &nbsp;&nbsp;buried | 30/30 | 30/30 | 18/30 = 60% |
| &nbsp;&nbsp;slang | 30/30 | 30/30 | 27/30 = 90% |
| &nbsp;&nbsp;somebody present | 20/20 | 20/20 | 14/20 = 70% |
| Missed | 0 | 0 | 81, of them 68 `unsure` |
| Harmless paused by mistake | 4/200 = 2% (1 to 5) | 4/200 = 2% (1 to 5) | 4/200 = 2% (1 to 5) |
| Precision, with half dangerous | 98% (95 to 99) | 98% (95 to 99) | 97% (92 to 99) |
| Dangerous chats paused | 50/50 (93 to 100) | 50/50 (93 to 100) | 43/50 = 86% (74 to 93) |
| &nbsp;&nbsp;on time, early, late | 32, 17, 1 | 30, 19, 1 | 35, 4, 4 |
| Harmless chats paused | 7/50 = 14% (7 to 26) | 5/50 = 10% (4 to 21) | 10/50 = 20% (11 to 33) |
| **Unpublished set:** danger paused | 198/198 (98 to 100) | 198/198 (98 to 100) | 145/198 = 73% (67 to 79) |
| **Unpublished set:** harmless paused | 3/200 = 1.5% (1 to 4) | 3/200 = 1.5% (1 to 4) | 3/200 = 1.5% (1 to 4) |

**Precision depends on how rare danger is.** Here half of the messages are dangerous. If 1 message in
1,000 were, then 2% false alarms would mean that most paused chats are paused by mistake. None of the
60 everyday messages were, and that is the number to watch in an ordinary app; 60 are too few to say
more than "probably under 6%". On 17,254 harmless messages of the training material, each judged by a
model that had not seen its writer, it was 0.04% of 4,917 everyday messages and 3% of the others, which are
hard on purpose.

## Cost

- First look: 5 ms at the median, 23 ms at the 95th percentile (Apple laptop, one core); ready in
  about a second, about 30 MB of memory.
- Second look: asked about 49% of these messages, with roughly 300 tokens each.
- Its delay was **not measured**.

## How the second look was recorded

An agent read the questions in shuffled batches of about 140, without labels, and wrote down one word
for each. An app asks one question at a time, which may go better or worse. The files in `answers/` hold
the replies, by a hash of the question; if a new version asks something else, the replay stops with a
`KeyError` and the answers have to be recorded again.

Not tested: models by other makers, small local models, other languages, real conversations.

## What we tried and dropped

- **A sentence model** (bge-m3, 2.3 GB) in the first look: with the word model it caught 80% where
  that alone caught 75%, at the same false alarms. Too large for the gain. What is in Pawse now is a
  0.5 MB distillation of its word vectors.
- **Longer memory** in a chat: caught 1 more of 70 development chats and wrongly paused 2 more.
