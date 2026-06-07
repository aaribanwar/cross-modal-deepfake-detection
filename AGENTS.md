`# AGENTS.md

## ⛔ Mandatory Rules (Read First, Apply Always)

These rules apply at every context start, mid-session, and after any restart.
Violating any of them is a hard error - not a judgment call.

1. **NEVER make any code change without explicit user approval first.**
   - Present the proposed change (file, location, what and why) and wait for the user to say "go ahead", "yes", "do it", or equivalent.
   - "Continue" or "proceed" on a previously approved plan is sufficient only if the exact change was described and approved in that same session before the context restart.
   - When in doubt: ask, do not act.

2. **NEVER commit or push without explicit user instruction.**

3. **After a context restart, always summarize what you know from AGENTS.md and ask the user how to proceed - do not resume coding autonomously.**

4. **If a command, path, class name, endpoint, or workflow is uncertain, say so explicitly.**
   - Do not invent commands or repository structure.

---

## Repository Context

### Known Facts
- **Language**: Python 3.x
- **UI Framework**: React/Vite frontend
- **ML Stack**: PyTorch multimodal EfficientNet-B0 detector exposed through FastAPI
- **Repository Type**: Application code for cross-model deepfake detection
- **FastAPI entry point**: `api/main.py`
- **Inference module**: `api/multimodal_detect.py`

### Project Structure
```
cross-model-deepfake-detection/
├── api/
│   ├── main.py
│   ├── deps.py
│   ├── models.py
│   ├── schemas.py
│   ├── config.py
│   ├── storage.py
│   ├── reporting.py
│   ├── multimodal_detect.py
│   ├── gradcam.py
│   └── routes/
│       ├── analyze.py
│       ├── history.py
│       ├── meta.py
│       └── reports.py
├── analyze_video.py
├── frontend/
├── tests/
│   ├── test_multimodal_detect.py
│   └── test_api_support.py
└── (remaining local checkpoints/datasets)
```

### Package / Module Areas
**Confirmed top-level areas:**
- `api/` - FastAPI HTTP layer, schemas, storage, reporting, and multimodal detector integration
- `frontend/` - standalone React frontend
- `tests/` - tests for API inference and support modules

---

## Verified Commands

| Command | Description | Notes |
|---------|-------------|-------|
| `source .venv/bin/activate && uvicorn api.main:app --reload --port 8000` | Run FastAPI backend | Executed successfully; backend serves `/api/v1` endpoints |
| `curl http://localhost:8000/api/v1/health` | Check FastAPI liveness | Executed successfully; returned `{"status":"ok"}` |
| `curl http://localhost:8000/api/v1/models` | List API model options | Executed successfully |
| `npm run dev` | Run React frontend from `frontend/` | Executed successfully |
| `npm run build` | Build standalone frontend | Executed successfully in `frontend/` |
| `python3 -m py_compile api/routes/analyze.py api/routes/meta.py api/deps.py api/models.py api/multimodal_detect.py tests/test_multimodal_detect.py` | Syntax-check changed backend files | Executed successfully |
| `python3 -m unittest tests/test_multimodal_detect.py` | Run lightweight multimodal fusion tests | Executed successfully |
| `python3 -m unittest tests/test_api_support.py` | Run API support module tests | Executed successfully |

### Local API + Frontend Workflow

For the current FastAPI + React integration, use two terminals:

1. Backend from repository root:
```bash
source .venv/bin/activate
uvicorn api.main:app --reload --port 8000
```

2. Frontend from `frontend/`:
```bash
npm run dev
```

`frontend/package.json` sets `VITE_API_BASE=http://127.0.0.1:8000/api/v1` for `npm run dev`. Open the frontend at `http://127.0.0.1:5173` to avoid WSL/browser `localhost` resolution issues.

The frontend loads the model catalog from `GET /api/v1/models`, which currently exposes only `MULTIMODAL_EFFICIENTB0`. The frontend uploads videos to `POST /api/v1/analyze` and displays the returned `AnalysisResult`.

The multimodal API requires the visual checkpoint. It resolves the video checkpoint from `CHECKPOINT_MULTIMODAL_VIDEO`, `VIDEO_MODEL_PATH`, or root `best_corrected_model.pt`. The audio checkpoint is optional and resolves from `CHECKPOINT_MULTIMODAL_AUDIO`, `AUDIO_MODEL_PATH`, or root `best_audio_model.pt`. If audio weights or audio track are missing, the API returns a visual-only fallback result with warnings.

Example backend startup with explicit checkpoints:
```bash
CHECKPOINT_MULTIMODAL_VIDEO=best_corrected_model.pt CHECKPOINT_MULTIMODAL_AUDIO=best_audio_model.pt uvicorn api.main:app --reload --port 8000
```

---

## Working Style

This repository follows a human-in-the-loop development workflow:
1. **Plan** the change and get approval
2. **Implement** after explicit approval
3. **Validate** via commands, tests, or user-reported run results
4. **Debug** using exact user-provided errors/logs

### Development Approach
- **Prefer small, focused changes** over large refactors
- **Follow existing patterns** in nearby files before creating new ones
- **Use exact evidence** from logs, errors, and test results
- **Inspect adjacent files** in the same module to match local conventions
- **Do not claim verification** unless something was actually tested
- **Do not say a fix is confirmed** unless validated by successful command/test/user report

### When Debugging
- Identify the **first meaningful exception** and root cause chain
- Separate **startup failures** from **runtime failures**
- Use **specific error messages** instead of generic guesses
- Ask for the most relevant missing output only when needed

---

## Boundaries & Constraints

### What NOT to assume
- Exact dataset availability or local file paths
- GPU availability or CUDA setup
- Model checkpoint compatibility without evidence
- Endpoint URLs/ports unless shown in code or run output
- Performance claims without benchmark evidence

### Before making changes
1. **Describe the change** (files, purpose, expected effect)
2. **Wait for approval** before editing
3. **Follow local patterns** from the same module/package
4. **Ask about uncertainties** rather than guessing

---

## Response Format

When helping with this repository:
1. **State diagnosis** briefly
2. **Propose minimal change** needed
3. **List specific files** to edit
4. **Provide validation steps** if known
5. **Mention what remains unverified**
6. **Separate confirmed facts from assumptions**
7. **Wait for approval** before implementing

---

## Frontend Agent Guide

Use this section when working on the frontend.

### Scope

- Building or refining React UI components in `frontend/src/`
- Preserving ML-evidence semantics in the UI (frames, probabilities, risk labels)
- Updating Storybook stories for new/changed components
- Updating Playwright tests for user-visible behavior
- Running frontend verification commands before reporting completion

Do not modify backend Python files unless explicitly requested.

### Frontend Architecture

- Entry: `frontend/src/main.tsx`
- Main page composition: `frontend/src/App.tsx`
- Shared types: `frontend/src/types/analysis.ts`
- Mock fixture: `frontend/src/mocks/analysisResult.ts`
- Shared helpers: `frontend/src/lib/`
- UI components: `frontend/src/components/`
- Storybook stories: `frontend/src/**/*.stories.tsx`
- Playwright tests: `frontend/tests/`

### Current API Contract

- Model catalog: `GET /api/v1/models`
- Analyze: `POST /api/v1/analyze`
- Model key: `MULTIMODAL_EFFICIENTB0`
- Upload type: video only (`.mp4`, `.avi`, `.mov`, `.mkv`, `.mts`, `.webm`)
- Default sample frames: `20`
- The backend returns `AnalysisResult`, matching `frontend/src/types/analysis.ts`
- Multimodal details in `result.report_payload`: `classification`, `video_score`, `audio_score`, `fused_score`, `audio_available`, thresholds

### ML-Evidence UX Constraints

- Clearly show which sampled frames are suspicious
- Show per-frame fake probability in a readable format
- Preserve risk semantics (`likely_real`, `uncertain`, `likely_fake`)
- Keep flagged-frame signaling visible and consistent
- Keep timeline/thumbnail/table/frame-detail selection synchronized
- Preserve distinction between multimodal verdict, fused confidence_score, and per-frame visual fake_probability
- Treat audio fallback warnings as user-visible evidence, not fatal errors

### Verification Commands (run in `frontend/`)

- Install: `npm install`
- Build app: `npm run build`
- Build Storybook: `npm run build-storybook`
- Run E2E tests: `npm run test:e2e`

### Playwright Guidance

- Prefer scoped locators (by labeled region/component) to avoid collisions
- Use `data-testid` only when semantic/accessible selectors are insufficient
- Cover both desktop and mobile behavior
- Keep assertions focused on visible user outcomes

### Storybook Guidance

- Include realistic states for likely fake, uncertain, and likely real
- Keep stories deterministic (avoid random values/time-based variance)
- Use mock fixture data from `frontend/src/mocks/analysisResult.ts`

### File/Commit Hygiene

- Do not commit generated artifacts (`dist/`, `storybook-static/`, `playwright-report/`, `test-results/`)
- Keep lockfile updates (`package-lock.json`) only when dependency changes are intentional

### Done Criteria (Frontend Task)

1. UI behavior requested by user is implemented
2. Related Storybook and Playwright coverage is updated as needed
3. `npm run build`, `npm run build-storybook`, and `npm run test:e2e` pass, or failures are documented clearly
4. Final report separates confirmed facts from assumptions/unverified items
