# Visitor Check-In Demo

A polished, local-only MVP that demonstrates how visitor profile reuse can reduce repetitive data entry. It is a learning and employer-demo project—not a production visitor-management system and not a replacement for existing security or badge procedures.

The app uses fictional data only. It does not connect to Google, Adecco, employee directories, production databases, badge hardware, or security systems. It never asks for government IDs, SSNs, passwords, or similar sensitive identifiers.

## How it works

The React kiosk sends ordinary HTTP requests to a FastAPI server. FastAPI validates each request with Pydantic, then SQLAlchemy reads or writes a local SQLite file. A first-time visitor creates a reusable profile; a returning visitor searches by email, confirms the partially masked match, and reuses that profile. Each submitted check-in creates a separate visit with a unique UUID. The browser renders that ID—only that ID—inside the QR code.

```text
React kiosk (localhost:5173)
        │ REST/JSON
        ▼
FastAPI (localhost:8000)
        │ SQLAlchemy
        ▼
Local SQLite file
```

## Database design

- `Visitor`: basic reusable contact details—name, email, phone, and company.
- `Host`: fictional host name, demo email, department, and active flag.
- `Business`: selectable business area and active flag.
- `Visit`: unique visit ID plus links to a visitor, host, and business; purpose, date/time, and status.

Tables are created automatically when FastAPI starts. Five fictional visitors, four fictional hosts, and five business areas are seeded when the database is empty.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Local server health |
| GET | `/api/visitors/search?email=...` | Find a visitor by email |
| GET | `/api/visitors/{id}` | Retrieve one visitor |
| POST | `/api/visitors` | Create a visitor profile |
| GET | `/api/hosts` | List active fictional hosts |
| GET | `/api/businesses` | List active business areas |
| POST | `/api/visits` | Create a check-in |
| GET | `/api/visits/{id}` | Retrieve a check-in |
| GET | `/api/visits/recent` | List recent check-ins |
| GET | `/api/dashboard/stats` | Dashboard totals |

Interactive API documentation is available at `http://localhost:8000/docs` while the backend is running.

## Install and run

Requirements: Python 3.10+ and Node.js 20+.

Open two PowerShell terminals from the `visitor-checkin-demo` folder.

### Terminal 1 — backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

If PowerShell blocks activation, you can run the virtual-environment Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

### Terminal 2 — frontend

```powershell
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**. No credentials are required.

## Deploy from GitHub with Render

The repository includes `render.yaml` and a multi-stage `Dockerfile`. A Render Blueprint creates one web service and one PostgreSQL database. The Docker image builds React, starts FastAPI, and serves both from one URL. PostgreSQL replaces local SQLite automatically through the `DATABASE_URL` environment variable.

1. In Render, choose **New > Blueprint**.
2. Connect the `Venkataratish/visitor-checkin-demo` GitHub repository.
3. Render detects `render.yaml`; review the `visitor-checkin-demo` service and `visitor-checkin-db` database.
4. Apply the Blueprint and wait for both resources to become available.
5. Open the generated `onrender.com` URL and use fictional demonstration data only.

Free database availability and expiration rules can change; review Render's current plan details before relying on it. This deployment remains a prototype without authentication or production privacy controls.

## Testing the flows

### First-time visitor

Choose **First Visit**, use any clearly fictional details, complete host/business/purpose, review, and submit. If you want to demonstrate John Smith as newly registered, delete `backend/visitor_demo.db` before starting, then change the seeded John Smith email or use another fictional email because duplicate emails are intentionally rejected.

Suggested new visitor:

- Name: Jordan Taylor
- Email: jordan.taylor@example.com
- Phone: 555-0199
- Company: Example Partners

### Returning visitor

Choose **Returning Visitor** and enter `john.smith@example.com`. Confirm the masked profile match. The full profile is then reused without re-entry. Select new visit details, review, and submit.

Other seeded demo emails include `maya.patel@example.com`, `elena.garcia@example.com`, `david.lee@example.com`, and `amina.yusuf@example.com`.

## Badge and printing

After submission, React receives the new visit and creates the visible QR code in the browser. Its content is only the generated UUID; it contains no name, email, phone, company, or other personal details. **Print Badge** calls `window.print()`. The print stylesheet hides the rest of the app so only the neutral demo badge prints.

## Intentionally not implemented

- Real company, employee, visitor, badge, or security integrations
- Authentication, access control, identity proofing, or authorization
- Host notifications, watchlists, approvals, or emergency workflows
- Government IDs, SSNs, passwords, biometrics, or sensitive identifiers
- Cloud hosting, telemetry, analytics, or production backups
- Official company branding or claims of production readiness

Comments marked `FUTURE INTEGRATION` show where an authorized enterprise integration might later occur. They do not implement one.

## What production would require

An organization would need security/privacy/legal review; an approved visitor-management platform; authentication and role-based access; encryption in transit and at rest; consent and retention policies; audit logging; accessibility and device testing; monitoring, backups, and incident response; secure secrets management; verified host data; abuse prevention; and integration testing with the authorized badge/security process. A production QR code should use a short-lived, server-validated token rather than expose a durable record identifier.

## Security and privacy notes

This local prototype minimizes its data fields but still stores entered contact details unencrypted in `backend/visitor_demo.db`. Use only fictional data. Delete that file to reset all local demo records. The confirmation step for returning visitors deliberately avoids treating possession of an email address as identity proof; it is a usability demonstration, not authentication.

## Tests and build checks

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest

cd ..\frontend
npm run build
```

## Important files to understand

1. `frontend/src/App.tsx` — all kiosk screens, routing, validation, badge, and dashboard.
2. `frontend/src/api.ts` — the small REST client that connects React to FastAPI.
3. `frontend/src/index.css` — design system, responsive styling, and print-only badge rules.
4. `backend/app/main.py` — API routes and app startup.
5. `backend/app/models.py` — SQLite table definitions and relationships.
6. `backend/app/schemas.py` — request validation and response shapes.
7. `backend/app/seed.py` — fictional starter data.
8. `backend/app/database.py` — SQLite connection and per-request sessions.

## 5-Minute Employer Demo

Note: the supplied database already contains John Smith so the returning flow works immediately. For the first-time portion, use Jordan Taylor below; then explain that John Smith represents a visitor registered on an earlier visit.

1. Open `http://localhost:5173` and point out the **Prototype Demo** label.
2. Select **First Visit**.
3. Register Jordan Taylor using `jordan.taylor@example.com`, `555-0199`, and Example Partners.
4. Select a host.
5. Select a business.
6. Select a purpose.
7. Review the visitor and visit information.
8. Submit the check-in.
9. Show that the QR badge contains the visit ID only.
10. Click **Print Badge** and show the clean print preview; cancel printing if desired.
11. Click **Start New Check-In**.
12. Select **Returning Visitor**.
13. Enter `john.smith@example.com`.
14. Show that the app finds a masked John Smith profile but does not assume identity.
15. Click **Yes, Continue**.
16. Show that his profile is automatically populated.
17. Select a different host and purpose.
18. Review and submit.
19. Show the new badge and unique visit ID.
20. Return home and open **Security/Admin Demo**.
21. Show both recorded visits and the updated totals.
