# RMBG2 Project Context

Every AI agent must read this file before making changes. Keep this file updated whenever architecture, dependencies, model choice, setup steps, known issues, or project priorities change.

Last updated: 2026-05-13
Workspace: `C:\Users\hasee\Documents\App Projects\rmbg2`

## Project Goal

Local web app for batch image background removal. It should run privately on the user's machine, avoid cloud APIs, avoid hardcoded secrets, stay simple to install on Windows, and keep upload history available in the browser UI.

## Current Architecture

- Backend: FastAPI app in `backend/main.py`.
- Background removal engine: `rembg` through `backend/bg_remover.py`.
- Default model: `birefnet-general-lite`, chosen as the best current balance of quality, local install simplicity, and moderate model size.
- Optional models exposed in the UI:
  - `birefnet-general-lite`: recommended default; newer BiRefNet architecture, about 213.6 MB ONNX download in rembg releases.
  - `isnet-general-use`: smaller quality fallback, about 170.4 MB ONNX download.
  - `silueta`: compact fast model, about 42.1 MB ONNX download.
  - `u2netp`: smallest/fastest fallback, about 4.4 MB ONNX download.
- Storage:
  - Local rembg model cache: `backend/models/rembg/`.
  - SQLite database: `backend/history.db`.
  - Original uploads: `backend/static/history/originals/`.
  - Processed PNGs: `backend/static/history/results/`.
  - Thumbnails: `backend/static/history/thumbnails/`.
- Frontend: single static file at `backend/static/index.html`.
- Startup scripts: `setup.bat` and `run.bat`.
- Model loading is lazy. The backend loads the selected model when the user clicks "Load Local Model" or processes the first image.
- `setup.bat` is self-bootstrapping: it uses an existing Python 3.11-3.13 if available, otherwise downloads Python 3.13.13 from python.org and installs it locally into `.python/Python313/`.

## Important Agent Rules

- Read this file first.
- Update the changelog section below after meaningful changes.
- Keep generated/runtime assets out of source control:
  - `backend/venv/`
  - `.python/`
  - `backend/models/`
  - `backend/history.db`
  - `backend/static/history/originals/`
  - `backend/static/history/results/`
  - `backend/static/history/thumbnails/`
- Do not reintroduce hardcoded API keys or Hugging Face tokens.
- Keep the app local-first and offline after first model download.
- Prefer small, focused changes over broad rewrites.
- If changing model behavior, update `backend/bg_remover.py`, the UI labels in `backend/static/index.html`, and this file together.

## Why BRIA RMBG-2.0 Was Replaced

The old implementation used `briaai/RMBG-2.0` through Hugging Face Transformers and PyTorch. It worked as a high-quality model, but it had several problems for this project:

- Hardcoded Hugging Face token in `backend/main.py` and `backend/bg_remover.py`.
- Heavy dependencies: `torch`, `torchvision`, `transformers`, `kornia`, `timm`, `scipy`, and Hugging Face tooling.
- Large duplicated model snapshots in `backend/models/`, with two `model.safetensors` files of about 885 MB each.
- `trust_remote_code=True`, which executes model repository code locally.
- BRIA self-hosted weights are non-commercial unless a separate commercial agreement exists.
- The project goal is lightweight local use, where `rembg` + ONNX Runtime is a better fit.

## Model Decision

Use `rembg[cpu]` as the local engine.

Default model: `birefnet-general-lite`.

Reasoning:
- Better current quality/size tradeoff than `u2netp` for general images.
- Much smaller than full BiRefNet rembg models, which are about 927.6 MB or larger.
- Much smaller than the previous duplicated BRIA cache in this project.
- No Hugging Face token.
- No PyTorch/Transformers runtime for the default path.
- Simple Python API and CLI.
- Uses rembg's first-class `birefnet-general-lite` session, so it stays inside the ONNX Runtime workflow.

Fallback choices:
- Use `u2netp` only when speed and tiny downloads matter more than quality.
- Use `silueta` for compact, fast general extraction.
- Use `isnet-general-use` when `birefnet-general-lite` is too slow or too large but `u2netp` quality is too weak.

Do not claim `birefnet-general-lite` is always better than BRIA RMBG-2.0. The tradeoff is local simplicity, no token, no Torch/Transformers stack, and much smaller local assets. BRIA RMBG-2.0 remains a strong quality model, but it is heavier and less convenient for this app's stated direction.

## Python Runtime

Current local observation on 2026-05-13:
- Existing `backend/venv` is broken because it points to missing `C:\Program Files\Python310\python.exe`.
- System `python` is `3.14.5`.
- Current `rembg` releases require Python `>=3.11,<3.14`.

Action needed before full runtime verification:
- Run `setup.bat`.

`setup.bat` now checks the Python version, downloads a local Python 3.13.13 if needed, and recreates a broken or unsupported virtual environment.

## Cleanup Opportunities

Safe to remove after confirming no personal history is needed:
- `.python/`: project-local Python installed by `setup.bat`; safe to recreate.
- `backend/venv/`: generated dependency folder; recreate with `setup.bat`.
- `backend/models/rembg/`: project-local rembg ONNX model cache; recreate by loading models again.
- old `backend/models/models--briaai--RMBG-2.0/`: old Hugging Face BRIA cache; no longer used after rembg migration.
- `backend/static/history/originals/`: user upload history.
- `backend/static/history/results/`: generated output history.
- `backend/static/history/thumbnails/`: generated thumbnail history.
- `backend/history.db`: SQLite history index.
- `backend/__pycache__/`: Python bytecode cache.

Do not delete user history unless the user explicitly agrees.

## Optimization Plan

Phase 1 - Completed baseline migration:
- Replace BRIA/PyTorch background remover with rembg/ONNX Runtime.
- Remove hardcoded Hugging Face token usage.
- Update dependencies to lightweight local stack.
- Update setup/run scripts for the new stack.
- Add `.gitignore` for generated files.
- Add this `context.md` project memory.

Phase 2 - Runtime repair:
- Install supported Python 3.11-3.13.
- Re-run `setup.bat`.
- Confirm `backend/venv/Scripts/python.exe backend/check_deps.py` passes.
- Start `run.bat`.
- Confirm `/health` returns `model_loaded: true` after first model load.

Phase 3 - Performance and memory:
- Benchmark `birefnet-general-lite`, `isnet-general-use`, `silueta`, and `u2netp` on the same sample images.
- Record average processing time, model download size, and acceptable/failing edge cases.
- Keep `birefnet-general-lite` as default unless it is too slow on the target machine.
- Add optional env var docs:
  - `RMBG_MODEL=birefnet-general-lite`
  - `RMBG_MODEL=isnet-general-use`
  - `RMBG_MODEL=u2netp`
  - `RMBG_ALPHA_MATTING=true`
- Consider a single backend queue if parallel browser uploads overload CPU.

Phase 4 - Storage hygiene:
- Add a `/history/clear` endpoint only if user wants in-app cleanup.
- Add max-history retention by count or disk size.
- Store normalized file extensions and avoid preserving potentially long original filenames.
- Consider writing outputs beside originals only when the user chooses "save history".

Phase 5 - Frontend improvements:
- Fix dark select dropdown styling if it renders poorly on Windows.
- Add a model selector with clearer "speed vs quality" state.
- Add per-image retry.
- Add a visible failure message from API errors.
- Replace CDN scripts with local vendored copies if offline-first behavior is required.
- Reduce one-note dark blue/purple palette if doing a design refresh.

Phase 6 - Packaging:
- Add a README with setup requirements, Python version, model choices, and cleanup instructions.
- Consider a one-click launcher that checks Python and venv health.
- Consider building a local desktop wrapper only after the web app is stable.

## Known Issues

- Runtime not fully verified after migration because only Python 3.14.5 is currently available and `rembg` does not support it.
- Existing `backend/venv` is broken and must be recreated.
- Existing history data may contain private uploads and generated outputs.
- Frontend still depends on CDN-hosted `lucide`, `jszip`, and `FileSaver`, so the UI is not fully offline until those are vendored.
- Browser queue currently sends two images concurrently; on CPU-only systems, this may slow total throughput.

## Changelog

### 2026-05-13

- Analyzed project structure and current BRIA RMBG-2.0 integration.
- Identified heavy runtime data: broken `backend/venv`, old Hugging Face model cache, local history database, and generated history images.
- Replaced `backend/bg_remover.py` with a local `rembg` wrapper.
- Updated `backend/main.py` to remove Hugging Face token/login flow and use local model health.
- Changed startup behavior to lazy-load the local model so the UI can choose a lightweight/quality model before first use.
- Updated `backend/database.py` to use an absolute DB path under `backend/`.
- Updated `backend/check_deps.py` for rembg/ONNX Runtime checks.
- Updated `backend/requirements.txt` to remove Torch/Transformers/BRIA dependencies and use `rembg[cpu]`.
- Updated `setup.bat` for Python 3.11-3.13 and broken venv recreation.
- Updated `run.bat` startup wording.
- Updated `backend/static/index.html` to remove Hugging Face token UI and expose local model selection.
- Added `.gitignore` for generated/runtime data.
- Removed `Huggingface API.txt` because the app no longer uses Hugging Face and token files should not stay in the project.
- Added this `context.md` AI-agent memory file.

### 2026-05-13 Model Recommendation Update

- Re-checked current background-removal models and rembg support.
- Found rembg 2.0.75 supports `birefnet-general-lite` as a first-class model session.
- Compared rembg release asset sizes:
  - `u2netp.onnx`: about 4.4 MB.
  - `silueta.onnx`: about 42.1 MB.
  - `isnet-general-use.onnx`: about 170.4 MB.
  - `BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx`: about 213.6 MB, used by `birefnet-general-lite`.
  - full BiRefNet general models: about 927.6 MB or larger.
- Changed default model from `u2netp` to `birefnet-general-lite`.
- Updated frontend model selector and setup guidance to make BiRefNet General Lite the recommended default while keeping ultra-light options available.

### 2026-05-13 Setup Bootstrap Update

- Updated `setup.bat` to locate an existing supported Python 3.11-3.13.
- If no supported Python is available, `setup.bat` now downloads the official Python 3.13.13 64-bit installer from python.org.
- Python is installed locally into `.python/Python313/` with pip included and without changing system PATH.
- The virtual environment is created from the supported/project-local Python and is recreated if broken or unsupported.
- Added `.python/` to `.gitignore`.
- Verified `setup.bat` on this machine: it downloaded Python 3.13.13, recreated `backend/venv/`, installed dependencies, and `backend/check_deps.py` passed.

### 2026-05-13 Project-Local Model Cache Update

- Changed `backend/bg_remover.py` to set `U2NET_HOME` to `backend/models/rembg/` before rembg creates sessions.
- `GET /health` now includes `model_dir` so the UI/API can confirm where models are loaded from.
- Updated `setup.bat` to create `backend/models/rembg/`.
- Moved existing downloaded `birefnet-general-lite.onnx` from `C:\Users\hasee\.u2net\` to `backend/models/rembg/`.
- Verified `bg_remover.load_model()` loads `birefnet-general-lite` successfully from the project-local model directory.
