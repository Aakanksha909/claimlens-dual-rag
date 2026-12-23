# ClaimLens — Dual-RAG Claims Review Workspace

ClaimLens is a local motor insurance claims review tool. It retrieves the applicable policy clauses and the selected claim's supporting records independently, then puts the evidence together for a reviewer. It is intended to demonstrate retrieval engineering rather than automate claim approval or rejection.

The dataset is entirely fictional: 12 claims across Indian cities, two sample policy versions, INR estimates and IST incident timestamps. The clauses are illustrative, not real insurance contracts or regulatory guidance.

[Architecture](assets/architecture.svg) · [Sample review output](assets/sample-review.html) · [Example API response](assets/example-response.json) · [Evaluation results](assets/evaluation.json) · [Engineering notes](docs/engineering-decisions.md)

## What the workspace does

- Browse and filter the claims queue; inspect the selected claim and its policy.
- Ask about missing documents, notification timing, deductible, exclusions, incident details or estimates.
- Route a question to the policy corpus, claim corpus, or both. Policy clauses and claim records have independent candidate sets and retrieval settings.
- Compare received records against policy conditions using deterministic checks. Exact record lookups supplement ranked retrieval when a check requires specific evidence.
- Inspect citations, selected records, top-K settings, cache hits, context size and optional provider token usage.
- Carry a short, claim-specific conversation across follow-up questions and close the session when finished.

## Architecture

![ClaimLens architecture](assets/architecture.png)

The policy pipeline uses clause-level chunks and adaptive top-K (2 for a focused query, 4 for a broad query). The claims pipeline uses record-level chunks and top-K of 3 or 4. The local mode uses keyword ranking and deterministic answer generation; it is not an LLM or vector search. Optional OpenAI mode adds embeddings, cosine similarity and a hybrid ranking score, plus an optional generated summary of the verified findings. The two corpora remain separate even when both are searched.

SQLite stores bounded owner-scoped sessions and persistent embedding vectors. Cache keys include the dataset version, embedding model and text hash. Context selection preserves entire source records; the optional model payload removes unused evidence and ranking metadata while retaining cited text.

## Run locally

Python 3.13 is the reference version. From the extracted project root:

```bash
python -m venv .venv
```

Activate the environment (`source .venv/bin/activate` on macOS/Linux; `.venv\Scripts\activate` in Windows Command Prompt), then:

```bash
python -m pip install -r requirements-dev.txt
python manage.py check
python manage.py runserver 127.0.0.1:8000
```

Open `http://127.0.0.1:8000/`. No API key is needed for offline mode. The Django adapter uses signed browser sessions and CSRF protection; the workspace data and application session store are local SQLite files. No Django database migrations are needed for the demo's signed-cookie session backend and separate SQLite store.

### Dependency-free preview

If Django dependencies cannot be installed, the same core service and interface can be exercised with Python's standard library:

```bash
python -m scripts.preview
```

Open the same local address. This is a preview adapter, not Django/DRF. It is the adapter used for the local HTTP smoke test in this release. Stop one server before starting the other.

### Optional OpenAI mode

Set `CLAIMLENS_MODE=openai` and `OPENAI_API_KEY` in your shell. Optional settings are listed in `.env.example` (the project does not automatically load `.env`). Restart the server. Only fictional sample data should be used. A configured provider sends the selected context to the API and may incur charges. Provider failures during retrieval or synthesis fall back to the local implementation; a missing key or dependency in explicitly enabled OpenAI mode returns a configuration error. The model summary is supplementary and must be checked against the source records. Citation ID validation is not proof of semantic entailment.

## Try these questions

Select `CLM-2026-0001` (Visakhapatnam):

| Question | Expected path |
| --- | --- |
| What is the policy deductible? | Policy |
| What was the repair estimate? | Claims |
| Which required documents are missing? | Both |
| Review this claim against the policy | Both |
| What about that again? | Previous topic, same claim |

The first claim has a provisional estimate of ₹2,85,000, missing incident photos and no surveyor report recorded. This is a review finding, not a payment recommendation. The demo intentionally does not infer coverage from missing records.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/claims/` | List the fictional claims |
| GET | `/api/claims/{claim_id}/` | Claim detail and policy version |
| POST | `/api/sessions/` | Start a claim-scoped session |
| POST | `/api/ask/` | Review a question with citations |
| DELETE | `/api/sessions/{session_id}/` | End a review session |

POST `/api/sessions/` accepts `{"claim_id":"CLM-2026-0001"}`. POST `/api/ask/` accepts the claim ID, the returned `session_id`, and a `question`. Use a same-origin browser session and CSRF token for mutations. See the [example output](assets/example-response.json) for response fields.

## Tests and validation

```bash
python -m pytest -q
python -m scripts.evaluate
python -m scripts.http_smoke
# With Django and Playwright Chromium installed:
python -m playwright install chromium
python -m scripts.browser_smoke --django --screenshots assets
```

Current local evidence: **48 core tests passed**, **21/21 fixed offline evaluation checks passed**, and the standard-library HTTP smoke test passed. The Django test module was skipped because the environment could not install Django/DRF. Chromium navigation was blocked by the environment; screenshots and browser validation are pending. GitHub Actions includes the Django integration and browser checks, but hosted CI, Docker build and live OpenAI requests have not been verified. See [validation notes](docs/validation.md) for scope and limitations.

A local-development Dockerfile is included (`docker build -t claimlens .` then `docker run --rm -p 127.0.0.1:8000:8000 claimlens`). It is not a production deployment recipe.

## Project layout

```text
claimlens/        # Catalogue, retrieval, review engine, session store, DRF views
  data/demo.json  # Fictional policies and claim records
  static/         # Responsive workspace (HTML/CSS/JavaScript)
config/           # Django settings, URL routing, WSGI
scripts/          # Preview, evaluation, HTTP and browser smoke checks
tests/           # Core and Django integration tests
assets/           # Architecture, example response, sample review and evaluation
docs/            # Engineering decisions and validation scope
```

This is an independent AI-assisted portfolio project, not a former employer's product. It contains no real client data or proprietary source. The local demo has browser-scoped sessions rather than production user authentication. Do not expose it publicly or use it for actual claims decisions without independent domain, privacy and security review.
