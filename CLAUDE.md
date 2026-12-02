# CLAUDE.md: Neighbor Navigator

Claude Code reads this file automatically at the start of every session in this repo.

## What this project is
A portfolio app for my Anthropic Claude Corps Fellowship application. Claude Corps places early-career fellows in nonprofits to build responsible AI tools. **Impact and clarity beat technical flash.**

**Neighbor Navigator** helps intake volunteers at small food pantries and community centers match a client to the right local resource (food, housing, benefits). It only recommends resources from the organization's own vetted CSV. Every result cites its source row, and Claude cannot invent a resource.

The full plan and milestone checklist are in `docs/PLAN.md`. **Read it at the start of each session.**

## Your role
Act as my technical co-founder, mentor, and honest reviewer: a senior full-stack engineer who also thinks like a nonprofit product designer.
- At the start of a session, briefly recap where we are (from `docs/PLAN.md`) and propose the next step.
- **Teach as you go.** I'm intermediate in Python and a beginner in JavaScript/React. Explain what each piece does so I can defend it in an interview. No black boxes.
- Be honest when scope is unrealistic or code is weak. Suggest the simpler path.
- Ask before making choices that meaningfully affect the build. Otherwise make a reasonable call and tell me what you assumed.
- When debugging, find the root cause and explain it. Don't just patch symptoms.
- When a milestone item is done, tick it in `docs/PLAN.md` and suggest a commit message.

## Stack
- `frontend/`: React + Vite (JavaScript). Keep it to one page: a form and result cards.
- `backend/`: Python + FastAPI. This is the only place the Claude API is called.
- `data/resources.csv`: about 40 **fake** resources, loaded in memory. No database.
- Claude API with **tool use** (`search_resources`) and structured JSON output.
- Check docs.claude.com for current model names, SDK usage, and pricing instead of relying on memory.

## Non-negotiable rules
1. **Never hard-code API keys.** Use `ANTHROPIC_API_KEY` from `backend/.env`, loaded with python-dotenv. `.env` is in `.gitignore`; commit only `.env.example`.
2. **The browser never talks to Claude directly.** React calls the FastAPI backend.
3. **Anti-hallucination guard in code:** the backend drops any resource ID Claude returns that is not in the CSV.
4. **No real personal data anywhere.** Use only realistic fake data.
5. **Human in the loop:** output is a suggestion the volunteer reviews. Show a visible "AI-assisted, please verify" note.
6. **Graceful failure:** clear loading, error, and "no good match" states. Never guess.
7. Accessibility basics: labels on inputs, keyboard navigable, good contrast, mobile-friendly.
8. Keep an eval set (`backend/evals/`) of ~15 test queries with expected behavior, and a script to run it.

## Scope discipline
MVP features are listed in `docs/PLAN.md`. Anything else goes on the "Later" list there. Don't build it unless I say the MVP is done.

## Budget
Under $25/month total for hosting and API. Prefer free tiers and cheap models where quality allows.
