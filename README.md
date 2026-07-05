# Creator Audience Analytics Dashboard

Prototype analytics system for turning website traffic into audience-demographic insights. The current milestone focuses on website analytics only, but the code is organized so additional social or email connectors can be added later without changing the dashboard contract.

## Stack

- Backend: FastAPI, SQLAlchemy, APScheduler
- Frontend: React + Vite + Recharts
- Storage: SQLite for local development, with a simple `DATABASE_URL` switch ready for PostgreSQL in cloud environments
- Data connectors: pluggable adapter layer with `demo` and GA4 implementations

## What this prototype does

- Pulls website audience data from a connector on startup and on a daily schedule
- Stores age, gender, location, device, and referral aggregates in a normalized database table
- Exposes filterable dashboard and CSV export endpoints
- Renders an interactive dashboard with date-range and traffic-segment filters
- Supports PDF export through the browser print flow and CSV export through the backend API

## Project structure

```text
backend/
  app/
    api/           HTTP routes and dependencies
    connectors/    Website analytics source adapters
    db/            Database engine and ORM base
    models/        SQLAlchemy models
    schemas/       API and domain schemas
    services/      Sync and dashboard aggregation logic
frontend/
  src/
    api/           HTTP client helpers
    components/    Reusable UI blocks
    hooks/         Dashboard data fetching
    types/         Shared frontend response types
```

## Local development

### 1. Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/run_dev.py
```

The API will start on `http://localhost:8000`. On first boot it seeds the database with 30 days of demo data so the dashboard is immediately usable.

The default backend CORS setup allows local frontend origins on `localhost` or `127.0.0.1`, including Vite fallback ports such as `5174` or `5175`. For deployed environments, set `CORS_ORIGINS` and optionally `CORS_ORIGIN_REGEX` explicitly in `.env`.

### 2. Frontend

```powershell
cd frontend
npm install
npm run dev
```

The dashboard will start on `http://localhost:5173`.

### 3. Run both with Docker

```powershell
docker compose up --build
```

That starts the API on `http://localhost:8000` and the dashboard on `http://localhost:5173`.

## Switching to GA4

1. Create a Google Analytics Data API access token flow for your property.
2. Copy `.env.example` to `.env`.
3. Set:

```env
SYNC_SOURCE=ga4
GA4_PROPERTY_ID=YOUR_PROPERTY_ID
GA4_ACCESS_TOKEN=YOUR_ACCESS_TOKEN
```

4. Restart the backend and call `POST /api/v1/sync` to backfill an initial date range.

Notes:

- GA4 demographic dimensions depend on property configuration, consent, and thresholding.
- If age or gender is unavailable in GA4 for a given range, the connector will return limited demographic coverage.
- If you want a stronger first-party fallback, the next connector to add should be a server-log or consented identity-enrichment adapter.

## Deployment

### Cloud backend

- Deploy the FastAPI app behind a managed container or app service.
- Point `DATABASE_URL` to PostgreSQL for scalable storage.
- Keep the scheduler enabled for daily sync, or move sync into a platform cron job hitting `POST /api/v1/sync`.
- Restrict CORS to the deployed frontend domain.

### Cloud frontend

- Build with `npm run build`.
- Serve the `frontend/dist` output from Netlify, Vercel, Cloudflare Pages, or an object-storage CDN.
- Set `VITE_API_BASE` to your deployed backend URL.

## Performance notes

- Dashboard queries read from pre-aggregated daily demographic rows rather than raw events.
- The backend stores indexed `metric_date`, `segment`, and `dimension_type` columns to keep filter queries fast.
- For larger production volumes, move to PostgreSQL and consider materialized summary views for frequently used time windows.

## API summary

- `GET /api/v1/health`
- `GET /api/v1/dashboard?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD&segment=All%20Traffic`
- `GET /api/v1/export/csv?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD&segment=All%20Traffic`
- `POST /api/v1/sync?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD`

## Next recommended step

Replace the demo connector with a fully authenticated GA4 service-account flow or an ETL job that lands data in your database daily. That will give you production-grade automation while preserving the current dashboard and storage model.
