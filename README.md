# BriaRemove

Local, private web app for batch image background removal. Runs entirely on your machine — no cloud APIs, no accounts, no upload of your images.

Built on FastAPI + [rembg](https://github.com/danielgatis/rembg) (ONNX Runtime). The default model is `birefnet-general-lite`, which gives a good quality/size tradeoff (~213 MB) for general images.

> The project originally used `briaai/RMBG-2.0` via Hugging Face Transformers + PyTorch (hence the name). It was migrated to a lightweight rembg/ONNX stack: no Hugging Face token, no Torch, smaller models, simpler install.

## Features

- Drag-and-drop batch background removal in the browser
- Multiple selectable models (quality vs speed tradeoffs)
- Local history with thumbnails (SQLite + filesystem)
- Self-bootstrapping Windows setup: downloads a local Python 3.13 if your system Python is unsupported
- Fully offline after the first model download

## Models

| Model | Size | Notes |
| --- | --- | --- |
| `birefnet-general-lite` (default) | ~213 MB | Best balance — newer BiRefNet architecture |
| `isnet-general-use` | ~170 MB | Smaller quality fallback |
| `silueta` | ~42 MB | Compact, fast |
| `u2netp` | ~4 MB | Smallest/fastest fallback |

Models download to `backend/models/rembg/` on first use.

## Quick Start (Windows)

```
setup.bat
run.bat
```

Then open <http://localhost:8000>.

`setup.bat` will:
1. Find a supported Python (3.11 – 3.13), or download Python 3.13.13 locally into `.python/` if none is installed.
2. Create `backend/venv/` and install dependencies from `backend/requirements.txt`.
3. Create the local model cache directory.

`run.bat` activates the venv, runs a quick dependency check, and starts the FastAPI server on `127.0.0.1:8000`.

## Manual Setup (any OS)

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

Requires Python 3.11, 3.12, or 3.13 (rembg constraint).

## Configuration

Optional environment variables:

- `RMBG_MODEL` — model name to use (default: `birefnet-general-lite`)
- `RMBG_ALPHA_MATTING` — `1`/`true` to enable alpha matting (slower, smoother edges)

## Project Layout

```
backend/
  main.py            FastAPI app + endpoints
  bg_remover.py      rembg/ONNX wrapper
  database.py        SQLite history
  check_deps.py      Startup dependency check
  requirements.txt
  static/
    index.html       Single-page frontend
.gitignore
context.md           Agent / project notes
setup.bat
run.bat
```

## Runtime Data (gitignored)

The following are excluded from version control and will be regenerated locally:

- `backend/venv/`, `.python/` — Python environment
- `backend/models/` — downloaded ONNX models
- `backend/history.db` — SQLite history
- `backend/static/history/{originals,results,thumbnails}/` — your uploaded and processed images

## Troubleshooting

- **DLL load error on ONNX Runtime** — install the Microsoft Visual C++ Redistributable: <https://aka.ms/vs/17/release/vc_redist.x64.exe>
- **Unsupported Python** — `setup.bat` will download Python 3.13 locally; manual installs need Python 3.11–3.13.
- **Broken venv** — delete `backend/venv/` and rerun `setup.bat`.

## License

No license file is included by default. Add one (e.g. MIT) before redistributing. The bundled models retain their own licenses — see the [rembg model list](https://github.com/danielgatis/rembg#models).
