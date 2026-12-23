# RAWVIEW — Blind Cultural Reviews

## Description

A cultural review platform built to keep social influence out of your first impression. You discover a work —
a painting, a film clip, thirty seconds of music, a poem or a novel's opening line — with no title, no author and
no public score. You rate it from 1 to 10 and say what you felt. Only then do the black bars on its wall label pull back, with the average
of the other reviews, your gap to it and an analysis of your own text.

## What it brings

Most review platforms show the crowd's verdict before you form your own. RAWVIEW inverts this: your rating comes
first, the comparison second. Over several works, it shows how your blind ratings sit against everyone else's
(harsher, more generous, singular or aligned) and points out when your wording leans on a work's reputation
rather than on what you felt.

## How it works

The "rate first, compare later" rule is enforced by the FastAPI backend, not just the UI: other people's reviews
of a work return 403 until you have rated it, and a second review of the same work is refused. Each review goes
through `ai_engine/`, a dependency-free Python module: a linear tone model (one weight per French word, learned
offline on Allociné reviews and exported to JSON, plus negation, intensifiers and extra weight after "mais"), contextual cues of social influence (appeal to reputation or authority,
anti-hype stance, recognised work, rating at odds with the text) and a rule-based reviewer profile. The next work
is never one you already rated and favours a type you have rated least. The SvelteKit frontend is a static
single-page app served by nginx, which proxies the API; PostgreSQL stores the reviews. Everything starts with
`docker compose up`.

## Status

Working end to end: blind discovery, rating, reveal, comparison, analysis and profile, on a demo catalogue of
13 public-domain works (8 to watch, view or hear) with clearly labelled example reviews. Tests check that no
title or author leaks through a media file's URL or metadata. The tone engine
reaches 92.0% accuracy on the 20,000 Allociné test reviews (65.8% for the hand-written lexicon it replaced, 93.4% for
TF-IDF with logistic regression); the precision of each social-influence cue is reported in the README. 111 pytest tests and a GitHub Actions CI that runs the full flow
under Docker Compose. Live demo with no API key at <https://rawview-kappa.vercel.app>: the same code, with the
static frontend and the FastAPI app in a Vercel Python function on an ephemeral SQLite database (reviews are not
kept). A 36-second demo video is in `docs/`.

## Tech Stack

`SvelteKit` · `TypeScript` · `FastAPI` · `SQLAlchemy` · `PostgreSQL` · `Python` · `nginx` · `Docker Compose` · `Vercel` · `pytest` · `GitHub Actions`
