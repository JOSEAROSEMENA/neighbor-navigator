# Project Plan: Neighbor Navigator

_Status: **M1–M4 done. Evals: Haiku 5.5 passed 16/16 at ~$0.001 per match. React UI working end to end. Next: M5 (Deploy). M0 notes in progress.**_

## Problem
Volunteers at the front desk of small food pantries and community centers have trouble matching a client to the right local food, housing, or benefits resource. The information sits in an outdated spreadsheet or in one experienced person's head.

**User:** A part-time or new intake volunteer.
**Core promise:** Only recommend resources from the org's own vetted list, cite each one, and never invent a resource.

## M0 discovery notes (fill in yourself)
- **User story:** _The volunteer is probably a member of a non profit or community center, and they may be dealing with someone who speaks a different language than them and is stressed out because they need essentials immediately?_
- **Common needs that walk in the door:** _food tonight, rent help, diapers, SNAP sign-up…_
- **Real-world input:** _I am not able to get this_
- **My personal "why":** _I believe that for a more equitable society we need to provide essentials to those who would otherwise be unable to procure them on their own. This helps close the gap of resource disparity so that those in need can focus on larger scale problems instead of wondering where food and shelter will come from._

## MVP scope (must have)
- A volunteer describes the need in plain language (household size, ZIP, language, need, timing)
- The app returns 1–5 matching resources from the CSV, each with "why this matches" and a source citation
- A clear "no good match found" state instead of guessing
- A client-friendly summary the volunteer can copy, in English or Spanish
- Loading, error, and empty states; mobile-friendly; a visible note that AI is in use
- An eval set of ~15 test queries with expected behavior

## Later (only if the MVP is done)
- Sending results by SMS
- An admin page for editing resources
- Map view
- More languages
- Usage analytics
- Login/auth
- "Last verified" staleness warnings

## Milestones (~30–40 hrs total)
- [ ] **M0 Discovery (2–3h):** User story, 5 real intake questions, talk to one real person if possible
- [x] **M1 Data (2–3h):** CSV schema + ~40 realistic fake resources in `data/resources.csv`
- [x] **M2 Backend (6–8h):** FastAPI app, `search_resources` function, Claude tool-use loop, ID validation, error handling, basic tests
- [x] **M3 Evals (2–3h):** ~15 test queries, including no-match, out-of-area, a Spanish request, and prompt-injection attempts; a run script
- [x] **M4 React UI (8–10h):** Form, result cards, states, copy-summary button, language toggle, accessibility basics
- [ ] **M5 Deploy (3–4h):** Env vars and secrets, hosting, monthly cost estimate
- [ ] **M6 Showcase (4–6h):** README, demo script, impact framing, reflection, interview prep

## Open questions
- Can I talk to anyone at a real food pantry or community center?
- Demo format: live link, recorded video, or both? (Assumed both.)
