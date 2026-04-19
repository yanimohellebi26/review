# RAWVIEW — A Disconnected Review Interface

## Description

A cultural review platform engineered to eliminate social influence bias. You discover a film, book, or album completely blind — no star rating, no popular consensus, no friend endorsements — leave your own honest impression, and only then see how the community responded. The AI then maps your response pattern to detect cognitive biases in your reviewing habits.

## What it brings

Most review platforms are designed to maximise engagement, which means surfacing popular opinion loudly. RAWVIEW inverts this: it prioritises your authentic first response before exposing you to social cues. Over time, the platform helps you understand your own reviewing biases — whether you're a contrarian, a hype follower, or a systematic critic — creating a more self-aware cultural consumption experience.

## How it works

The SvelteKit frontend enforces a strict "blind first, compare later" flow — the UI physically prevents seeing community scores before submitting a review. The FastAPI backend runs NLP modules in sequence: sentiment analysis flags the emotional tone, bias detection compares your language patterns to established cognitive bias signatures, clustering groups similar reviewers, and a collaborative filter generates personalised recommendations based on taste similarity. Everything is containerised with Docker Compose for clean local development.

## Status

🔄 Core review flow and NLP modules complete — recommendation engine in active development.

## Tech Stack

`SvelteKit` · `FastAPI` · `Python` · `NLP` · `Hugging Face` · `Docker Compose` · `PostgreSQL`
