# Engineering decisions

## Two retrieval paths, not two copies of the same chatbot

Policy text has stable clause boundaries and a version applicability window. Claims have incident reports, workshop estimates, document registers and optional survey/invoice records. They are indexed separately with different top-K defaults. The rule-based router can select either corpus or both. A broad review expands the search query with the relevant review topics. The demo is claim-scoped and does not support cross-customer comparisons or bulk portfolio decisions.

## Retrieval versus deterministic checks

Ranking finds relevant source passages. For a comparison that depends on a particular record (e.g., the notification rule and incident timestamps), an exact-ID lookup ensures the mandatory record is considered. Ranked and exact lookups are labeled separately in the response. This is deliberately not a pure free-form document QA system: it prefers deterministic findings for numerical and checklist questions. Similarity/relevance is never labeled answer accuracy. Offline search uses a small synonym-aware lexical scorer; it is not BM25 or semantic embeddings. Optional OpenAI mode combines cosine similarity (0.7 weight) and lexical relevance (0.3 weight), with a simple threshold. These weights are baseline choices, not empirically optimal parameters.

## Context and caching

The evidence budget is enforced in UTF-8 bytes, with whole source records retained. Findings without all required evidence in the selected context are suppressed. Before optional LLM synthesis, compact JSON omits irrelevant records, titles, scores and ranking metadata while retaining cited text and findings. The prompt is limited to a 12,000-byte envelope plus bounded completion settings. This is a conservative size guard, not exact model tokenization. The provider's actual reported input/output tokens and embedding tokens are exposed when available. No percentage cost or latency savings are claimed.

Embedding keys use SHA-256 of the version/model/text tuple, persisted in SQLite. Query embeddings are cached as well as document vectors. A changed text, dataset version or model causes a cache miss. Old cache rows are retained locally; periodic cleanup is not implemented. The implementation does not use FAISS or pgvector, which are not necessary for this tiny corpus.

## Conversations and API boundaries

SQLite stores the last eight review turns, scoped by a browser owner, session UUID and claim ID. Sessions expire after 24 hours of inactivity; new sessions clean expired rows. Explicit close removes history. A simple topic carry-over resolves a narrow set of follow-up pronouns; it is not general conversational entity resolution. Django uses signed cookies and CSRF protection. There is no identity provider, role-based access control, rate limiter or production audit trail. The preview server is a loopback-only development adapter, not an alternate production framework.

## Insurance safety and data

All locations are real Indian cities, while policies and claims are fictional. No personal names, addresses, registration numbers or insurer identities are stored. The synthetic notification check assumes the recorded incident time is the discovery time. It does not handle actual policy wording, endorsements, statutory requirements, investigation, fraud scoring or payment calculation. Missing evidence is reported as missing, not treated as proof of exclusion. Optional generated text is labeled as a model summary and only citation IDs are validated; no semantic entailment guarantee is made. The deterministic findings remain the primary review output.

## Scope trade-offs

The sample size is intentionally small for reproducible local runs. This is a read-only review workspace, not an ingestion/OCR pipeline or full claims management product. The UI and API expose evidence and diagnostics so a reviewer can inspect the retrieval process. Django/DRF integration, browser behavior and real provider calls require separate validation in an environment where those dependencies are available.
