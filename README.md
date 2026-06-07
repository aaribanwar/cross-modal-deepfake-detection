# Cross-Model Deepfake Detection

FastAPI + React application for multimodal deepfake detection using an EfficientNet-B0 model with visual and optional audio analysis.

## Architecture

- **Backend**: FastAPI (`api/main.py`)
- **Inference**: `api/multimodal_detect.py` — EfficientNet-B0 with visual frame scoring and optional audio scoring
- **Frontend**: React + TypeScript + Vite (`frontend/`)
- **CLI wrapper**: `analyze_video.py` — thin CLI around the same detector

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Frontend:

```bash
cd frontend
npm install
```

## Run Backend

```bash
source .venv/bin/activate
uvicorn api.main:app --reload --port 8000
```

Check the API:

```bash
curl http://localhost:8000/api/v1/health
curl http://localhost:8000/api/v1/models
```

## Run Frontend

```bash
cd frontend
npm run dev
```

Open `http://127.0.0.1:5173`.

## CLI Usage

```bash
python analyze_video.py <video_path> [--video-checkpoint PATH] [--audio-checkpoint PATH] [--sample-frames N] [--json]
```

## Checkpoints

The visual checkpoint is required. Resolution order:

1. `CHECKPOINT_MULTIMODAL_VIDEO` env var
2. `VIDEO_MODEL_PATH` env var
3. Root `best_corrected_model.pt`

The audio checkpoint is optional. Resolution order:

1. `CHECKPOINT_MULTIMODAL_AUDIO` env var
2. `AUDIO_MODEL_PATH` env var
3. Root `best_audio_model.pt`

If the audio checkpoint or audio track is missing, the API runs visual-only fallback and returns warnings.

## Verify

```bash
python3 -m py_compile api/routes/analyze.py api/routes/meta.py api/deps.py api/models.py api/multimodal_detect.py tests/test_multimodal_detect.py
python3 -m unittest tests/test_multimodal_detect.py
```

Frontend checks:

```bash
cd frontend
npm run build
npm run test:e2e
```

For the full API contract, see `API.md`.
