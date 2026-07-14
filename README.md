# Free Exercise + Rehab API (v2 — real GIFs)

A free, self-hosted API covering **normal exercises and rehab-style
filtering**, with real animated GIF demonstrations for every exercise.

**Live API:** https://exercise-api-sage.vercel.app
**Interactive docs:** https://exercise-api-sage.vercel.app/docs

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
| `GET /docs` | Interactive Swagger docs (for browsing/testing only — not used by your app's code) |

Every exercise object includes:
- `gif_url` — real animated GIF (hosted free via GitHub raw CDN)
- `video_search_url` — YouTube search fallback (not a guaranteed direct video)
- `is_rehab_friendly` — heuristic boolean, see disclaimer above

## Run locally (optional — not needed since it's already deployed)
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs

## Deployment — Vercel (this is what's actually live)

This project is structured for Vercel's Python serverless runtime:
```
api/index.py       ← Vercel serverless entry point (exports `app`)
app/main.py          ← the FastAPI app logic
app/exercises.json   ← the exercise data
vercel.json          ← routes all requests to api/index.py
requirements.txt
```

**Steps used to deploy:**
1. Push the repo to GitHub (root contains `api/`, `app/`, `vercel.json`, `requirements.txt`).
2. https://vercel.com → Sign Up → **Continue with GitHub** (no card required for Hobby plan).
3. **Add New... → Project** → import the repo → Deploy (auto-detected via `vercel.json`).
4. Live at `https://exercise-api-sage.vercel.app`.

**Advantages over Render/Railway for this project:**
- No credit-card verification hold needed to sign up.
- No 15-minute sleep/spin-down — Vercel serverless functions respond
  immediately, no 30-60s cold-start wait after inactivity.

**Redeploying after changes:** push new commits to the connected GitHub repo
— Vercel automatically rebuilds and redeploys on every push to the main branch.

## Alternative: Render / Railway (if you ever move off Vercel)
Both still work with this codebase's `app/` folder plus a `render.yaml` /
`Procfile` (see project history) if you want a traditional always-running
server instead of serverless — useful if you later need WebSockets or very
long-running requests, which serverless functions don't support well.

## Example (live)
```bash
curl "https://exercise-api-sage.vercel.app/exercises/rehab?bodyPart=back&limit=5"
curl "https://exercise-api-sage.vercel.app/exercises/bodyPart/shoulders"
curl "https://exercise-api-sage.vercel.app/exercises/search?name=push-up"
```

## Node.js integration
See `exerciseApiService.js` for a ready-made service module, plus
`example-usage.js` and `express-routes-example.js` for usage patterns.

## License
- Exercise/GIF data: exercise-library, MIT License.
- This API wrapper: use freely.
