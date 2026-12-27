# Privacy

What people write in these moments is about as sensitive as data gets. This is what Pawse does with it.

| What | Where it goes | How long it stays |
|---|---|---|
| Each message | Read in your process by the offline check. | Until the call returns. |
| The guard's state | You keep it between messages: five numbers and flags, none of the words. | As long as you keep it. |
| The question for the second look | To the function you pass as `ask`, and wherever that sends it. | Pawse keeps it until the next message. Your model's provider has its own rules. |

- **Nothing else leaves.** Pawse opens no connection, writes no file, and has no telemetry. A test
  fails if a module of the package imports anything that could.
- **Nothing is logged.** Printing a `Verdict` leaves out the question. When your model fails, Pawse
  keeps the *kind* of error only, because the error's own text may repeat the message.
- **The numbers are sensitive too.** A state, a risk or "this chat was paused" says something about a
  person's health. Store them as you would health information: with the chat, for no longer than the
  chat, away from analytics and logs. Delete them when the person deletes the chat.
- **The second look sends words out.** The question holds the message and up to ten before it, by the
  same person. If your model runs elsewhere, that provider reads them, for about half of ordinary
  messages. To keep everything on your own machines, use a local model (`examples/any_model.py`) or
  no second look, and read in [SAFETY.md](SAFETY.md) what that costs.
- **A paused chat sends nothing.** Once a chat is paused, no message of it goes to the second look.
- **Your side matters more than ours.** Check that your web server, error tracker and model provider
  do not record message bodies.
