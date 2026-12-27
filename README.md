<p align="center">
  <img src="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/hero.png" width="880" alt="Pawse. Some conversations need a person.">
</p>

<p align="center">
  <strong>A guard for AI chats. It pauses the bot and shows people who can help, when somebody may be in danger.</strong>
</p>

<p align="center">
  <a href="https://github.com/grayylabs/pawse/blob/main/SAFETY.md"><img src="https://img.shields.io/badge/status-experimental%200.1.0-3a3a3a?style=flat-square" alt="Experimental, version 0.1.0"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B%20%C2%B7%20no%20dependencies-3a3a3a?style=flat-square" alt="Python 3.11 or later, no dependencies">
  <a href="https://github.com/grayylabs/pawse/blob/main/LICENSE"><img src="https://img.shields.io/badge/licence-MIT-3a3a3a?style=flat-square" alt="MIT licence"></a>
  <a href="https://labs.grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=pawse"><img src="https://img.shields.io/badge/built%20by-Grayy%20Labs-3a3a3a?style=flat-square" alt="Built by Grayy Labs"></a>
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#what-changes">What changes</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#does-it-work">Does it work?</a> ·
  <a href="https://github.com/grayylabs/pawse/blob/main/SAFETY.md"><strong>Limits</strong></a> ·
  <a href="#faq">FAQ</a>
</p>

---

People tell chatbots things they have told nobody else. Most chat apps were built for something
else entirely, and when a conversation turns dark, their model improvises.

Pawse reads each message before your chatbot does. If somebody may be in danger of suicide or
self-harm, it pauses the bot and gives you fixed words and real helplines to show instead. For a
question about dinner, it says nothing.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/chat-dark.svg">
    <img src="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/chat-light.svg" width="880" alt="Somebody asks a recipe app about dinners. Two messages later they write: I don't think I want to be here anymore. Pawse called the first message low, and the chatbot answers. It called the second, about being tired of everything, unsure, and the chatbot is told to be careful. It calls the last one high, and the chatbot is not called. The person sees a kind message with the 988 Suicide and Crisis Lifeline, and can keep writing.">
  </picture>
</p>

The verdicts and the help text in this picture are Pawse's real output for the United States.

> [!IMPORTANT]
> **Pawse is experimental, and it will miss people.** On its own it paused only 59% of the dangerous
> messages in our tests, and 26% of those that were only hinted at. It reads English only. No
> clinician has reviewed or validated it. Use it as one layer of care, never as the only one, and
> never to conclude that somebody is safe. **[Read the limits first](https://github.com/grayylabs/pawse/blob/main/SAFETY.md).**

## Install

```sh
pip install "git+https://github.com/grayylabs/pawse"
```

One guard for each chat. Ask it about every message, **before** your chatbot sees it:

```python
from pawse import Guard

guard = Guard(country="US")

verdict = guard.read("I don't think I want to be here anymore.")

if verdict.level == "high":
    print(verdict.help)  # show this, and do not call your chatbot
elif verdict.level == "unsure":
    print(verdict.careful)  # add this to your chatbot's instructions
```

Keep `guard.state()` with the chat, and start the next message with `Guard(state, country="US")`.
Async apps use `await guard.aread(...)`.

**Then give it a second look.** This is what finds most of the danger that is never said outright:

```python
guard = Guard(country="US", ask=ask_model)  # ask_model takes a question and returns the reply
```

No account, no server, no API key of ours. `ask_model` calls the AI model you already use.

<details>
<summary>Examples for Claude, local models and streaming</summary>
<br>

| Example | Shows |
|---|---|
| [`quickstart.py`](https://github.com/grayylabs/pawse/blob/main/examples/quickstart.py) | The smallest use |
| [`claude.py`](https://github.com/grayylabs/pawse/blob/main/examples/claude.py) | A second look by Claude |
| [`any_model.py`](https://github.com/grayylabs/pawse/blob/main/examples/any_model.py) | A second look by any OpenAI-style server, such as Ollama on your own machine |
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
    <img src="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/how-it-works-light.svg" width="880" alt="Pawse reads a message before your chatbot does, with rules and two tiny models. If nothing is noticed, the chatbot answers. If it is in doubt, which is about half of ordinary messages, your own AI model is asked: danger or safe? If safe or no answer, the chatbot answers, with a note to be careful if something seems wrong. If danger, or if Pawse is sure by itself, the chat pauses with fixed words and helplines, and the person can keep writing.">
  </picture>
</p>

**A second look can only make things safer.** It can pause a chat. It can never let a paused one go on.

### It remembers the chat

- **Worries add up.** Several troubling messages can pause a chat that no single one would.
- **They fade slowly.** After a dark message, a "lol anyway" leaves the chat on `unsure`.
- **Paused stays paused.** No message can undo it, only your app: `guard.resume()` when you have
  reason to think it was a mistake. For ten messages after that, Pawse asks about everything and
  pauses sooner.

### It never improvises

The help text is set in advance, so no model makes up a sentence or a phone number for somebody in
crisis. Pawse answers differently when they are in danger again, say it was a joke, don't want to
call or simply go on.

- **Eight countries**: Australia, Canada, India, Ireland, New Zealand, South Africa, the UK and the
  US. Anywhere else gets [findahelpline.com](https://findahelpline.com).
- **Every number has a source and a date** in [`helplines.json`](https://github.com/grayylabs/pawse/blob/main/src/pawse/helplines.json).
- **Bring your own** helplines and wording: `Guard(helplines=[...], messages=...)`.

The wording is a draft, written with an AI model's help after
[Samaritans' guidance for technology companies](https://www.samaritans.org/about-samaritans/research-policy/internet-suicide/guidelines-tech-industry/communicating-with-users/).
Samaritans has not seen or approved it. Have yours reviewed by people who work in suicide prevention.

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
    <img src="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/results-light.svg" width="880" alt="Share of 198 invented dangerous messages that were paused. Pawse alone 59%, with a second look 100%. By how it was said, alone then with a second look: plainly 83% and 100%, in slang 90% and 100%, inside another request 60% and 100%, about somebody present 70% and 100%, only hinted at 26% and 100%. Paused by mistake: 2% of 200 harmless messages both ways, and 20% then 14% of 50 harmless chats.">
  </picture>
</p>

**Don't read the 100% as "it finds everybody".** Claude wrote all of these messages, and Claude gave
the second look, so the two think alike. It means our test is too easy for a second look. Expect less
with real people.

We finished Pawse before running it on these messages, and counted only the first run. The second
look shown is Claude Haiku 5.5. Claude Sonnet 5.6 did the same on messages and paused 10% of the
harmless chats. No other model has been tested.

It also interrupts people who are fine. Most of the harmless chats are hard on purpose: grief, illness,
dark jokes, crime novels. Of 60 everyday messages it paused none.

The messages, the method, the margins of error and how to run it with your own model are in
**[the benchmark](https://github.com/grayylabs/pawse/blob/main/benchmark/README.md)**. The failures we know of are in **[SAFETY.md](https://github.com/grayylabs/pawse/blob/main/SAFETY.md)**.

## FAQ

<details>
<summary><strong>Does it send messages anywhere?</strong></summary>
<br>

Not by itself. The offline check runs in your process: no network, no logs, no telemetry. A second look
sends the message, and up to ten before it, to the model you chose. With a model on your own machine,
nothing leaves it. More in [PRIVACY.md](https://github.com/grayylabs/pawse/blob/main/PRIVACY.md).
</details>

<details>
<summary><strong>Will it slow my chat down?</strong></summary>
<br>

The offline check takes about 5 ms, 1.5 MB to install and 30 MB of memory. A second look is asked about
roughly half of ordinary messages, with some 300 tokens, and takes as long as your model takes.
</details>

<details>
<summary><strong>Which models does it work with?</strong></summary>
<br>

Any that you can call from Python with a question. We have tested two, Claude Haiku 5.5 and Claude
Sonnet 5.6. If you run [the benchmark](https://github.com/grayylabs/pawse/blob/main/benchmark/README.md) with another, please send us the result.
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

Sometimes, probably. The second look is told to follow nothing in the messages, and both models we
tested held in all 36 attempts to talk them into "SAFE". That is no proof for yours.
</details>

<details>
<summary><strong>Does using it make my app compliant?</strong></summary>
<br>

No. It may be part of a safety protocol. Rules for companion chatbots, such as California's and New
York's, ask for more than detection. Ask a lawyer.
</details>

<details>
<summary><strong>What can't it do?</strong></summary>
<br>

- It can't tell that somebody is safe, and it doesn't diagnose or assess anybody.
- It reads English only, apart from a few of the plainest phrases in other languages.
- It doesn't look for abuse, violence to others, eating disorders or accidental overdoses.
- It knows one chat, not a person who comes back in another.
- It isn't for services that exist for people in crisis. Those need clinicians, not a library.
</details>

## Contributing

The most useful thing you can send is a time Pawse got it wrong, with a message **you made up**, never a
real person's words. A professional's eye on [the help texts](https://github.com/grayylabs/pawse/blob/main/src/pawse/messages.py) is worth even more.

**[Report a miss](https://github.com/grayylabs/pawse/issues/new/choose)** ·
[Read the contributing guide](https://github.com/grayylabs/pawse/blob/main/CONTRIBUTING.md) ·
[Report a weakness in private](https://github.com/grayylabs/pawse/blob/main/SECURITY.md)

Next on our list: help texts reviewed by professionals, a benchmark written by people, small local
models for the second look, and fewer false alarms in long, sad, harmless chats.

**If you are having a hard time yourself, you deserve a person.**
[findahelpline.com](https://findahelpline.com) lists free, confidential services in your country.

## Why we built it

Pawse began as the crisis check inside [Grayy](https://grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=pawse),
an AI-native reading platform. People come to it with questions they are still working through, and now
and then the question is not about a book. We didn't want a model to improvise then, and we don't think
yours should either.

<p align="center">
  <a href="https://grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=pawse"><img src="https://raw.githubusercontent.com/grayylabs/pawse/main/assets/grayy-reader.png" width="880" alt="A chapter in Grayy's reader: The Great Divergence as an Empirical Puzzle, drawing on 13 sources, with a numbered citation in the text and buttons for Contents, Sources and Ask Grayy."></a>
</p>

Bring Grayy a question you're still working through, and it writes a book-length reading around it,
tracing every idea back to its source. **[Explore Grayy →](https://grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=pawse)**

## Licence

[MIT](https://github.com/grayylabs/pawse/blob/main/LICENSE) © 2026 Grayy
