# REVOKE WHAT?

**A credential revocation completeness auditor.**

Disabling a compromised account does not necessarily invalidate credentials that were already issued to other services. REVOKE WHAT? demonstrates this gap with a deterministic, multi-service simulation and an independently callable audit.

## What it demonstrates

Alice has credentials at four simulated services. An account revocation request is sent to each service, but the services process it differently:

| Service | Simulated behaviour |
|---|---|
| Email | Revokes immediately |
| Calendar | Revokes after one simulation step |
| Files | Revokes after three simulation steps |
| Legacy API | Continues accepting the credential |

The auditor checks service-side credential acceptance rather than assuming that disabling the account means access has ended. At the final stage, the first three services reject Alice's credentials while Legacy API still accepts its credential. The overall verdict is **REVOCATION INCOMPLETE**.

## Run locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q
python main.py
python app.py
```

Open http://127.0.0.1:5000.

## Web application

The Flask application serves the frontend and exposes the API from the same origin:

- `GET /api/state` — inspect current simulation state
- `POST /api/reset` — reset the browser's simulation
- `POST /api/revoke` — disable Alice and request service revocation
- `POST /api/advance` — advance simulated propagation time
- `POST /api/audit` — run an audit

The browser interface calls these endpoints. The backend owns the simulation and returns the audit data. Per-browser state is stored in Flask's signed session cookie, so separate visitors do not share the same demo state.

## Threat model and limitations

This is a controlled educational prototype. The services and credentials are simulated; it does not connect to real identity providers, revoke production tokens, or demonstrate a live vulnerability in a named service. The Legacy API is an intentionally non-revoking test case. The project illustrates why systems should verify credential acceptance at downstream services rather than treating a successful account-disable operation as proof of complete revocation.

The session cookie is suitable for this isolated demonstration, not a production identity or security system. A production implementation would require real service adapters, authenticated administrative actions, durable audit records, secure session management, and careful handling of credential material.
