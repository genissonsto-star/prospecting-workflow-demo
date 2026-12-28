# Prospecting Workflow

Synthetic ICP scoring, opt-in eligibility, prioritized queue and human-reviewed outreach drafts; no sending.

> Portfolio demonstration built with AI-assisted development. Uses synthetic data; it is not a claim of deployed client work.

## Overview

Demonstrate a sales development workflow using fictional companies and opt-in flags. Compute fit using transparent rules, then generate a draft only for eligible leads and review it manually.

## Features

- Explainable ICP scoring with industry, company size and stated need
- Opt-in eligibility gate before draft generation
- Human review queue and activity state
- No scraping, external contact collection, enrichment, or messaging

## Quick start

Requires Python 3.10+ (no dependencies).

```bash
python server.py --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Data persists in a local SQLite file, ignored by Git. To start a fresh test dataset, choose a new database path using `--db demo-fresh.sqlite3`.

## Architecture

```mermaid
flowchart LR
    U[Browser UI] -->|JSON actions| S[Python HTTP API]
    S --> D[Domain rules and validation]
    D --> S
    S --> DB[(SQLite state)]
    S -->|JSON state| U
```

- `domain.py`: independent business rules, seeded sample data and derived state.
- `server.py`: local HTTP API with transactions and bounded JSON requests.
- `index.html`: accessible, responsive browser interface.
- `test_domain.py` and `test_server.py`: automated tests of behavior and persistence.

GET `/api/state` returns the list and computed metrics. POST `/api/action` accepts JSON domain actions and returns the updated state; invalid actions return HTTP 400.

## Tests

```bash
python -m unittest discover -v
```

## Scope & safety

This is an offline example for synthetic data. It does not scrape, harvest contact information, send messages or validate legal compliance. A real deployment needs verified consent, opt-out handling, applicable privacy compliance, and user access controls.
