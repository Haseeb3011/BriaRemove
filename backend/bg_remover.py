import os
from dataclasses import dataclass
from pathlib import Path

from PIL import Image
import io


BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models" / "rembg"


def _env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class RemoverStatus:
    engine: str
    model_name: str
    model_dir: str
    model_loaded: bool
    alpha_matting: bool


class LocalBackgroundRemover:
    """Small local background-removal wrapper around rembg/ONNX Runtime."""

    def __init__(self):
        self.session = None
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("U2NET_HOME", str(MODEL_DIR))
        self.model_name = os.getenv("RMBG_MODEL", "birefnet-general-lite")
        self.alpha_matting = _env_flag("RMBG_ALPHA_MATTING", False)

    @property
    def model(self):
        return self.session

    def status(self) -> RemoverStatus:
        return RemoverStatus(
            engine="rembg",
            model_name=self.model_name,
            model_dir=str(MODEL_DIR),
            model_loaded=self.session is not None,
            alpha_matting=self.alpha_matting,
        )

    def load_model(self, model_name: str | None = None):
        if model_name and model_name != self.model_name:
            self.model_name = model_name
            self.session = None

        if self.session is not None:
            return True

        try:
            from rembg import new_session
        except ImportError as exc:
            raise RuntimeError(
                "The lightweight local remover is not installed. Run setup.bat "
                "with Python 3.11, 3.12, or 3.13."
            ) from exc

        print(f"Loading local rembg model '{self.model_name}' from {MODEL_DIR}...")
        self.session = new_session(self.model_name)
        print("Background removal model loaded successfully.")
        return True

    def process_image(self, image_data: bytes) -> bytes:
        if self.session is None:
            self.load_model()

        try:
            with Image.open(io.BytesIO(image_data)) as image:
                image.verify()
        except Exception as exc:
            raise ValueError("Uploaded file is not a valid image.") from exc

        from rembg import remove

        return remove(
            image_data,
            session=self.session,
            alpha_matting=self.alpha_matting,
        )


bg_remover = LocalBackgroundRemover()
