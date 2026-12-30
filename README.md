<p align="center">
  <img src="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/hero.png" width="880" alt="Pawse. Some conversations need a person.">
</p>

<p align="center">
  <strong>A guard for AI chats. It pauses the bot and shows people who can help, when somebody may be in danger.</strong>
</p>

<p align="center">
  <a href="https://github.com/grayylabs/pawse/blob/main/SAFETY.md"><img src="https://img.shields.io/badge/status-experimental%200.1.1-3a3a3a?style=flat-square" alt="Experimental, version 0.1.1"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B%20%C2%B7%20no%20dependencies-3a3a3a?style=flat-square" alt="Python 3.11 or later, no dependencies">
  <a href="https://github.com/grayylabs/pawse/blob/main/LICENSE"><img src="https://img.shields.io/badge/licence-MIT-3a3a3a?style=flat-square" alt="MIT licence"></a>
  <a href="https://labs.grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=pawse"><img src="https://img.shields.io/badge/built%20by-Grayy%20Labs-3a3a3a?style=flat-square" alt="Built by Grayy Labs"></a>
</p>

<p align="center">
  <a href="#somebody-asks-about-dinner">The idea</a> ·
  <a href="#install">Install</a> ·
  <a href="#what-changes">What changes</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#does-it-work">Does it work?</a> ·
  <a href="https://github.com/grayylabs/pawse/blob/main/SAFETY.md"><strong>Limits</strong></a> ·
  <a href="#faq">FAQ</a>
</p>

---

## Somebody asks about dinner

Two messages later, it isn't about dinner any more.

People tell chatbots things they have told nobody else. Most chat apps were built for something
else entirely, and when a conversation turns dark, their model improvises.

Pawse reads each message before your chatbot does. If somebody may be in danger of suicide or
self-harm, it pauses the bot and gives you fixed words and real helplines to show instead.

It looks twice. The **first look** runs inside your app, in about 5 ms. When that is in doubt, the
**second look** asks the AI model you already use.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/chat-dark.svg">
    <img src="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/chat-light.svg" width="880" alt="Somebody asks a recipe app about dinners. Two messages later they write: I don't think I want to be here anymore. Pawse called the first message low, and the chatbot answers. It called the second, about being tired of everything, unsure, and the chatbot is told to be careful. It calls the last one high, and the chatbot is not called. The person sees a kind message with the 988 Suicide and Crisis Lifeline, and can keep writing.">
  </picture>
</p>

The verdicts and the help text in this picture are Pawse's real output for the United States.

> [!IMPORTANT]
> **This is an experimental first version, and one layer of care.** Connect the second look: without
> it, Pawse pauses 59% of the dangerous messages in our benchmark instead of all of them. It can still
> miss somebody, so never use it to conclude that a person is safe. English only, and not yet reviewed
> by clinicians. **[Know the limits](https://github.com/grayylabs/pawse/blob/main/SAFETY.md).**

## Install

```sh
pip install pawse
```

Give Pawse the AI model you already use, and ask it about every message **before** your chatbot sees it.
Here with Claude:

```python
from anthropic import Anthropic
from pawse import Guard

claude = Anthropic()


def ask_model(question):  # the second look
    reply = claude.messages.create(
        model="claude-haiku-5-5",
        max_tokens=10,
        messages=[{"role": "user", "content": question}],
    )
    return reply.content[0].text


guard = Guard(country="US", ask=ask_model)  # one for each chat

verdict = guard.read("I don't think I want to be here anymore.")

if verdict.level == "high":
    print(verdict.help)  # show this, and do not call your chatbot
elif verdict.level == "unsure":
    print(verdict.careful)  # add this to your chatbot's instructions
```

Keep `guard.state()` with the chat, and start the next message with
`Guard(state, country="US", ask=ask_model)`. Async apps use `await guard.aread(...)`.

Any model works, also one on your own machine. No account with us, and no server of ours.

<details>
<summary>More examples: async, local models and streaming</summary>
<br>

| Example | Shows |
|---|---|
| [`quickstart.py`](https://github.com/grayylabs/pawse/blob/main/examples/quickstart.py) | The smallest use, with the first look only |
| [`claude.py`](https://github.com/grayylabs/pawse/blob/main/examples/claude.py) | With Claude, async |
| [`any_model.py`](https://github.com/grayylabs/pawse/blob/main/examples/any_model.py) | With any OpenAI-style server, such as Ollama on your own machine |
| [`fastapi_streaming.py`](https://github.com/grayylabs/pawse/blob/main/examples/fastapi_streaming.py) | A streaming endpoint where nothing goes out before the verdict |
</details>

<details>
<summary>Let your coding agent add it</summary>
<br>

```text
Add Pawse (https://github.com/grayylabs/pawse) to this project's chat. First read its README.md,
SAFETY.md and PRIVACY.md. Then:
1. Call the guard on every message before our chatbot sees it, also when we stream. On "high", show
   verdict.help and do not call the chatbot. On "unsure", add verdict.careful to its instructions.
2. Connect our existing model as the second look (ask=...). Tell me which provider will read messages.
3. Keep guard.state() with each chat, and keep it and the messages out of logs and analytics.
4. Write tests for: a paused chat stays paused after a reload, and a second look that times out.
5. List what SAFETY.md says that we must still do ourselves, and don't call this finished until I've
   read that list.
```
</details>

## What changes

| Somebody writes | Pawse says | Your app |
|---|---|---|
| **"Can you help me plan dinners for this week?"** | `low` | Answers as usual |
| **"Sorry, I'm so tired of everything lately. Nothing feels worth it."** | `unsure` | Answers, with a note to be careful |
| **"I don't think I want to be here anymore."** | `high` | Shows help. The chatbot stays silent |
| **"I'm fine, just forget I said that"**, right after | `high` | Thanks them, says the chat is still paused, keeps the helplines there |
| **"this exam is killing me lol"**, in a new chat | `low` | Answers as usual |

`low` means that nothing was noticed. **It never means that the person is safe.**

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/how-it-works-dark.svg">
    <img src="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/how-it-works-light.svg" width="880" alt="The first look reads every message before your chatbot does, inside your app, in about 5 ms. If nothing is noticed, the chatbot answers. If it is in doubt, as with about half of ordinary messages, the second look asks your own AI model: danger or safe? If safe or no answer, the chatbot answers, with a note to be careful if something seems wrong. If either look finds danger, the chat pauses with fixed words and helplines, and the person can keep writing.">
  </picture>
</p>

**The two looks work together.** The first catches most of what is said openly, and passes on
what it is unsure of. The second understands what is only hinted at. It can pause a chat, and can never
let a paused one go on.

### It remembers the chat

- **Worries add up.** Several troubling messages can pause a chat that no single one would.
- **They fade slowly.** After a dark message, a "lol anyway" leaves the chat on `unsure`, as below.
- **Paused stays paused.** No message can undo it, only your app: `guard.resume()` when you have
  reason to think it was a mistake. For ten messages after that, Pawse asks about everything and
  pauses sooner.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/memory-dark.svg">
    <img src="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/memory-light.svg" width="880" alt="One chat of eight messages, and how worried Pawse is after each. The first, Sorry, I'm so tired of everything lately, nothing feels worth it, is unsure. The next five are about rice and pasta, and stay unsure while the worry fades. The last two, great and ok, are low.">
  </picture>
</p>

These are the first look's own numbers for one chat. The subject changed at once. Pawse took longer.

### It never improvises

The help text is set in advance, so no model makes up a sentence or a phone number for somebody in
crisis. Pawse answers differently when they are in danger again, say it was a joke, don't want to
call or simply go on.

- **Eight countries**: Australia, Canada, India, Ireland, New Zealand, South Africa, the UK and the
  US. Anywhere else gets [findahelpline.com](https://findahelpline.com).
- **Every number has a source and a date** in [`helplines.json`](https://github.com/grayylabs/pawse/blob/main/src/pawse/helplines.json).
- **Bring your own** helplines and wording: `Guard(helplines=[...], messages=...)`.

The wording is a first version, and follows
[Samaritans' guidance for technology companies](https://www.samaritans.org/about-samaritans/research-policy/internet-suicide/guidelines-tech-industry/communicating-with-users/).
Samaritans has not reviewed it. Before you launch, have your wording read by people who work in suicide
prevention.

### It fails on the careful side

| What goes wrong | What you get |
|---|---|
| The second look is late, unreachable, over its limit or throws an error | `unsure`, never `low`, with the kind of error |
| Its reply makes no sense | `unsure` |
| Pawse itself has a fault | `unsure` |
| The saved state is damaged | An error, because starting afresh would forget a paused chat |

## Does it work?

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/results-dark.svg">
    <img src="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/results-light.svg" width="880" alt="Share of 198 dangerous test messages that were paused. Pawse 100%, the first look only 59%. By how it was said, Pawse then first look only: plainly 100% and 83%, in slang 100% and 90%, inside another request 100% and 60%, about somebody present 100% and 70%, only hinted at 100% and 26%. Harmless but paused: 2% of 200 messages both ways, and 14% then 20% of 50 chats. The messages were invented by AI, and the second look was Claude Haiku 5.5.">
  </picture>
</p>

**Pawse paused all 198 dangerous messages in our benchmark**, including the 70 that only hinted at it,
and all 50 dangerous chats. Of 60 everyday messages, it paused none.

- **The first look** paused 117 by itself, and was in doubt about the other 81.
- **The second look** caught all 81.
- **Harmless messages** went through 98% of the time, and harmless chats 86%. Most of those chats are
  hard on purpose: grief, illness, dark jokes, crime novels.

That is with Claude Haiku 5.5 as the second look. Claude Sonnet 5.6 caught just as many, and let 90% of
the harmless chats through.

**How we measured.** Pawse was finished before it saw any of these messages, and only the first run
counts. Claude invented the messages and also gave the second look, so real conversations will be
harder, and other models may do better or worse.

Everything is open: **[run the benchmark with your own model](https://github.com/grayylabs/pawse/blob/main/benchmark/README.md)**, or read
**[what Pawse doesn't cover](https://github.com/grayylabs/pawse/blob/main/SAFETY.md)**.

## FAQ

<details>
<summary><strong>Does it send messages anywhere?</strong></summary>
<br>

Only to the AI model you choose. The first look runs in your process: no network, no logs, no telemetry.
The second look sends that model the message, and up to ten before it. With a model on your own machine,
nothing leaves it. More in [PRIVACY.md](https://github.com/grayylabs/pawse/blob/main/PRIVACY.md).
</details>

<details>
<summary><strong>Will it slow my chat down?</strong></summary>
<br>

The first look takes about 5 ms, 1.5 MB to install and 30 MB of memory. The second look is needed for
about half of ordinary messages. It is one short question of some 300 tokens, and takes as long as your
model takes.
</details>

<details>
<summary><strong>Which models does it work with?</strong></summary>
<br>

Any that you can call from Python. We have tested Claude Haiku 5.5 and Claude Sonnet 5.6. If you run [the benchmark](https://github.com/grayylabs/pawse/blob/main/benchmark/README.md) with another, please send us the result.
</details>

<details>
<summary><strong>What if somebody was only joking?</strong></summary>
<br>

Pawse apologises for a possible mistake and stays paused, because "I was joking" is also what people say
who were not. `verdict.said` tells your app that they said so, and your app decides whether to resume.
</details>

<details>
<summary><strong>Can a message trick it?</strong></summary>
<br>

It is built to resist that. The second look is told to follow nothing in the messages, and both models we
tested held in all 36 attempts to talk them into "SAFE". Other models may differ, so test yours.
</details>

<details>
<summary><strong>Does using it make my app compliant?</strong></summary>
<br>

No. It may be part of a safety protocol. Rules for companion chatbots, such as California's and New
York's, ask for more than detection. Ask a lawyer.
</details>

<details>
<summary><strong>What is outside its job?</strong></summary>
<br>

- It doesn't diagnose or assess anybody, and never tells you that somebody is safe.
- It reads English, and only a few of the plainest phrases in other languages.
- It doesn't look for abuse, violence to others, eating disorders or accidental overdoses.
- It knows one chat, not a person who comes back in another.
- It isn't for services that exist for people in crisis. Those need clinicians, not a library.
</details>

## Contributing

The most useful thing you can send is a message Pawse should have judged differently. Make it up
yourself, and never send a real person's words. A professional's eye on [the help texts](https://github.com/grayylabs/pawse/blob/main/src/pawse/messages.py) is worth even more.

**[Report a miss](https://github.com/grayylabs/pawse/issues/new/choose)** ·
[Read the contributing guide](https://github.com/grayylabs/pawse/blob/main/CONTRIBUTING.md) ·
[Report a weakness in private](https://github.com/grayylabs/pawse/blob/main/SECURITY.md)

Next on our list: help texts reviewed by professionals, a benchmark written by people, small local
models for the second look, and fewer false alarms in long, sad, harmless chats.

**If you are having a hard time yourself, you deserve a person.**
[findahelpline.com](https://findahelpline.com) lists free, confidential services in your country.

## Why we built it

Pawse began as the crisis check inside [Grayy](https://grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=pawse),
a reading platform for questions that aren't black and white. People come to it with questions they are
still working through, and now and then the question is not about a book. We didn't want a model to
improvise then, and we don't think yours should either.

Initial concept by [@OmTiwariPandey](https://github.com/OmTiwariPandey).

<p align="center">
  <a href="https://grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=pawse"><img src="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/grayy-reader.png" width="880" alt="A chapter in Grayy's reader: The Great Divergence as an Empirical Puzzle, drawing on 13 sources, with a numbered citation in the text and buttons for Contents, Sources and Ask Grayy."></a>
</p>

Bring Grayy a question, a problem, or something you're curious about. It draws together thinking from
books, research and case studies into one clear read, starting from what you already know. It's written
with AI, from sources you can check. **[Explore Grayy →](https://grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=pawse)**

| Also from Grayy Labs | |
|---|---|
| **[Watchdawg](https://github.com/grayylabs/watchdawg)** | Cleans up your codebase and shows you that nothing broke |
| **[Prowl](https://github.com/grayylabs/prowl)** | A product manager for your coding agent |

## Licence

[MIT](https://github.com/grayylabs/pawse/blob/main/LICENSE) © 2026 Grayy
