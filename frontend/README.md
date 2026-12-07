# WeatherMind AI - Frontend

React + Vite + TypeScript dashboard for the WeatherMind AI backend (Fes, Morocco).

## Requirements
- Node.js 20+ and npm
- Java backend running on `http://localhost:8080` (needed from Phase 2)

## Setup
```bash
npm install
npm run dev            # http://localhost:5173
```
Start the backends first: Spring Boot on `http://localhost:8080` (which itself calls FastAPI on port 8000).

## How the frontend reaches the backend
By default `VITE_API_BASE_URL` is empty: the browser calls `http://localhost:5173/api/...` and the Vite dev server
proxies `/api` to `VITE_PROXY_TARGET` (`http://localhost:8080`). The browser sees one origin, so **no CORS
configuration is needed** on the backend.

To call the backend directly instead, set `VITE_API_BASE_URL=http://localhost:8080` and add
`backend-optional/CorsConfig.java` to the Spring Boot project (adjust its package). Restart `npm run dev` after any `.env` change.

## Scripts
| Command | Purpose |
|---|---|
| `npm run dev` | Dev server on port 5173 (with API proxy) |
| `npm run build` | Type-check and production build |
| `npm run preview` | Preview the build (same proxy) |
| `npm run lint` | ESLint |

## Pages and endpoints
| Page | Source |
|---|---|
| Dashboard | `GET /api/weather/current`, `GET /api/python/predictions`, `GET /api/python/health` (reachability only) |
| Predictions | `GET /api/python/predictions` (model and variable filters, chart, table) |
| Model performance | Static adapter `src/data/modelReports.ts`, copied from `ml-model/reports/model_comparison.csv` and `best_models.csv` (validation and test kept separate) |
| History | `GET /api/predictions` (search, filters, sorting, pagination), `POST /api/predictions/sync` |
| Users | `GET /api/users`, `POST /api/users` (no login endpoint exists, so none is implemented) |

Not used by the UI: `GET /api/predictions/city/{city}` and `/model/{model}` (History filters the full list in the browser).

## API layer
`src/api/axiosClient.ts` (timeout, error normalisation), `weatherApi.ts`, `predictionApi.ts`, `userApi.ts`.
Every response is validated with Zod (`src/types/`); an unexpected payload shows an explicit error instead of a broken page.

## Assumptions to verify
- Wind speed is displayed in km/h and pressure in hPa (`src/utils/variables.ts`).
- Forecast times carry "Z" and are shown in UTC; the current-weather time has no zone and is shown as received.
- `POST /api/users` is sent as `{ username, email, password }`; `GET /api/users` is read as `{ id, username, email }`.
  Any other field (such as a password hash) is dropped and never displayed.

## Notes
- ML forecasts are generated from the latest rows of `weather_features.csv`; they are not real-time observations.
