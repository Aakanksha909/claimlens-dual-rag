# Validation record

## Executed locally

| Check | Result | Scope |
| --- | --- | --- |
| `python -m pytest -q` | 48 passed, 1 module skipped | Core retrieval, routing, checks, citation IDs, cache invalidation, session isolation, memory, context budget, mock provider |
| `python -m scripts.evaluate --output assets/evaluation.json` | 21/21 | 14 fixed answer cases + 7 independent ranked-retrieval checks |
| `python -m scripts.http_smoke` | Passed | Actual loopback stdlib HTTP adapter, page and static assets, JSON API, cookie and CSRF flow, session lifecycle, follow-up |
| `python -m compileall -q claimlens config scripts tests manage.py` | Passed | Python syntax, including Django adapter |
| `node --check claimlens/static/claimlens/app.js` | Passed | JavaScript syntax only |

## Pending / blocked

- Django and Django REST Framework were unavailable in the build environment. A dependency installation attempt failed due to network/DNS restrictions. The Django-specific test module was skipped; `manage.py check`, real DRF API tests and Django browser smoke have not run. The CI configuration includes those checks.
- The browser smoke test was attempted against the running local preview, but managed Chromium policy blocked localhost navigation (`ERR_BLOCKED_BY_ADMINISTRATOR`). No browser success or actual application screenshot is claimed. `assets/sample-review.html` is a static rendering of a real offline response, not a browser capture. Browser tests and screenshot capture are provided for a normal environment.
- Live OpenAI embedding and generation requests are unverified. Provider behavior was tested using mocks only, including cache hits and failure fallback. No measured API cost or latency benchmark is available.
- Docker build, hosted GitHub Actions and production security review have not run.

The fixed evaluation set is a regression check on fictional data, not a held-out accuracy metric or a real insurance validation. The API and UI are local development software only.
