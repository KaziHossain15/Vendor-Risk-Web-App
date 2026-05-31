# Vendor Risk Web App

Full-stack vendor risk management application with **Software Inventory Management**, CVE vulnerability scanning via the [CIRCL CVE-Search API](https://vulnerability.circl.lu/api/), and asset-to-software linking.

## Project Structure

```
backend/
  app/
    main.py              # FastAPI application entry point
    models.py            # SQLAlchemy models (CompanyAsset, SoftwareInventory, AssetSoftware)
    schemas.py           # Pydantic validation schemas
    database.py          # Database engine and session
    routes/
      software.py        # POST/GET/DELETE /software
      assets.py          # POST /assets/{id}/software/{id}
    services/
      cve_scanner.py     # Background CVE lookup and caching
frontend/
  src/
    components/SoftwareInventory.tsx
    api/software.ts
    types/software.ts
```

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API docs: http://127.0.0.1:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/software` | Add software package; triggers async CVE scan |
| `GET` | `/software` | List all registered software with scan status |
| `DELETE` | `/software/{id}` | Remove a software package |
| `POST` | `/assets/{asset_id}/software/{software_id}` | Link software to a company asset |

## CVE Background Scanning

When software is added via `POST /software`, FastAPI `BackgroundTasks` calls the CIRCL API at `https://vulnerability.circl.lu/api/search/{vendor}/{product}`. Results are cached in the `software_vulnerabilities` table and the scan status is updated to:

- **pending** — scan in progress
- **scanned** — complete, no critical CVEs (CVSS ≥ 7.0)
- **critical** — one or more high/critical vulnerabilities found
- **error** — API lookup failed
