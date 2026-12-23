# RAWVIEW — Blind Cultural Reviews

## Tagline
Rate a work without knowing what it is, then compare — the API keeps other people's scores hidden until you have rated.

## Description
A full-stack cultural review platform that inverts the usual review experience: you rate an anonymised work
(a painting, a film clip, a music excerpt or a text, with no title, author or public score) before seeing anything else, then the work is
revealed with the others' average, your gap to it and an analysis of your text. An explainable Python engine
scores the tone of the review, flags social-influence cues in its wording and builds a reviewer profile from your
blind-rating gaps. Built with SvelteKit + FastAPI, PostgreSQL, Docker Compose.

## Motivation
Most review platforms surface popular opinion first. RAWVIEW protects the first impression by enforcing a
"rate first, compare later" flow at the API level, then helps users see how their own judgement relates to
everyone else's.

## Tech Stack
- **Frontend**: SvelteKit 2 (Svelte 5), TypeScript, static build served by nginx
- **Backend**: FastAPI, Pydantic 2, SQLAlchemy 2
- **Database**: PostgreSQL 16 (SQLite for local runs and tests)
- **Analysis**: `ai_engine/`, plain Python — linear tone model with exported weights, social-influence cues, reviewer profile; evaluated with scikit-learn on Allociné
- **DevOps**: Docker Compose with healthchecks, GitHub Actions (ruff, pytest, eslint, svelte-check, build, compose run)

## Key Features
- "Rate first, compare later" enforced by the API (403 before rating, 409 on a second review)
- Tone with negation, intensifiers and contrast ("mais"), returning the words behind the verdict: 92.0% accuracy on 20,000 Allociné test reviews (65.8% for the former hand-written lexicon)
- Social-influence cues: appeal to reputation, argument from authority, anti-hype stance, recognised work, rating at odds with the text
- Reviewer profile (harsh, generous, singular, aligned, nuanced) from the gap between blind ratings and the others' average
- Next work never already rated, favouring the least-rated type
- Demo catalogue of 13 works (paintings, silent film clips, music excerpts and texts, all public domain) with labelled example reviews
- Media files served under opaque names with metadata stripped, checked by tests

## Skills Demonstrated
- Full-stack development with SvelteKit and FastAPI
- Explainable NLP without heavyweight models, measured against baselines on a public dataset
- Enforcing a product rule server-side, covered by tests
- Docker Compose orchestration and CI that runs the real flow end to end

## Category
`Web App` · `NLP` · `SvelteKit` · `FastAPI` · `Full-Stack`

## Status
Working prototype, deployed online with no API key (static SvelteKit + FastAPI in a Vercel function, ephemeral
SQLite: reviews are not kept); demo video in `docs/rawview-demo.mp4`

## Links
- Live demo: https://rawview-kappa.vercel.app
- GitHub: https://github.com/yanimohellebi26/review
