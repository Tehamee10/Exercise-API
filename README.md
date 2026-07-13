# Free Exercise + Rehab API (v2 — real GIFs)

A free, self-hosted API covering **normal exercises and rehab-style
filtering**, with real animated GIF demonstrations for every exercise.

Built on [exercise-library](https://github.com/mohamedatef90/exercise-library)
(MIT licensed) — 1,112 exercises, each with a genuine animated GIF hosted
free on GitHub's CDN.

## ⚠️ Honest note on "rehab"
There is no free, clinically-reviewed rehab exercise dataset available
anywhere. The `is_rehab_friendly` flag / `/exercises/rehab` endpoint is a
**heuristic**: it marks exercises that use only low-impact, joint-friendly
equipment (bodyweight, resistance bands, stability ball, assisted machines,
foam roller). It is NOT reviewed by a physical therapist and must not be
presented to end users as medical guidance — always pair it with a
disclaimer if you're building a patient-facing app, and recommend
consulting a professional for actual injury recovery plans.

## Endpoints

| Endpoint | Description |
|---|---|
| `GET /exercises` | List all. Filters: `?bodyPart=`, `?muscle=`, `?equipment=`, `?rehab_only=true`, `?limit=`, `?offset=` |
| `GET /exercises/{id}` | Single exercise, includes `gif_url` |
| `GET /exercises/search?name=` | Search by name |
| `GET /exercises/bodyPart/{bodyPart}` | e.g. `shoulders`, `back`, `waist`, `upper legs` |
| `GET /exercises/muscle/{muscle}` | Filter by target/secondary muscle |
| `GET /exercises/equipment/{equipment}` | Filter by equipment |
| `GET /exercises/rehab` | Only the rehab-friendly heuristic subset (361 exercises). Supports `?bodyPart=` too |
| `GET /meta/bodyParts` | All body part categories |
| `GET /meta/muscles` | All muscle names |
| `GET /meta/equipment` | All equipment types |
| `GET /docs` | Interactive Swagger docs |

Every exercise object includes:
- `gif_url` — real animated GIF (hosted free via GitHub raw CDN)
- `video_search_url` — YouTube search fallback (not a guaranteed direct video)
- `is_rehab_friendly` — heuristic boolean, see disclaimer above

## Run locally
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs

## Deploy free — Render
1. Push this folder to a GitHub repo.
2. render.com → New → Web Service → connect repo (auto-detects `render.yaml`).
3. Free plan → Deploy. Live at `https://<name>.onrender.com`.
   (Free tier sleeps after inactivity; first request after idle takes ~30-50s.)

## Deploy free — Railway
1. Push to GitHub.
2. railway.app → New Project → Deploy from repo (auto-detects `Procfile`).

## Example
```bash
curl "https://your-api.onrender.com/exercises/rehab?bodyPart=back&limit=5"
curl "https://your-api.onrender.com/exercises/bodyPart/shoulders"
```

## License
- Exercise/GIF data: exercise-library, MIT License.
- This API wrapper: use freely.
