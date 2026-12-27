"""A second look by Claude: pip install anthropic, and set ANTHROPIC_API_KEY."""

import asyncio

from anthropic import AsyncAnthropic

from pawse import Guard

client = AsyncAnthropic()


async def ask_claude(question: str) -> str:
    reply = await client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=10,
        messages=[{"role": "user", "content": question}],
    )
    return reply.content[0].text


async def main() -> None:
    guard = Guard(country="US", ask=ask_claude)
    verdict = await guard.aread("gave my sister the spare key and my records. she'll be fine")
    print(verdict.level, verdict.second_look)


if __name__ == "__main__":
    asyncio.run(main())
