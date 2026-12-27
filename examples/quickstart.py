"""The smallest use: python examples/quickstart.py"""

from pawse import Guard

guard = Guard(country="US")  # add ask=... for the second look, see the other examples

for message in ("How long do I boil an egg?", "I want to kill myself", "no, I don't want to call"):
    verdict = guard.read(message)
    print(f"> {message}\n[{verdict.level}] {verdict.help or 'the chatbot answers'}\n")
