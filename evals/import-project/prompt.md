---
max_turns: 40
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

First, as test data, create a folder ./weather-bot containing:
- `README.md`: "# weather-bot\nA Discord bot that posts the morning forecast. Runs on a Raspberry Pi with cron at 07:00. Uses the Open-Meteo API (no key needed)."
- `.env`: "DISCORD_TOKEN=abc123notarealtoken"
- `bot.py`: "print('forecast')"

Then create a new digital brain in ./Brain for Sam (software engineer), with no projects and without making it my default vault, and add the project ./weather-bot to that brain. I can't answer questions, so go ahead with the import plan without waiting for me.
