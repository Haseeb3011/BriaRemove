import ctypes
import sys


def show_error(title, message):
    try:
        ctypes.windll.user32.MessageBoxW(0, message, title, 0x10 | 0x0)
    except Exception:
        pass


print("Checking dependencies...")

if sys.version_info < (3, 11) or sys.version_info >= (3, 14):
    msg = (
        "Unsupported Python version.\n\n"
        "This app now uses the lightweight rembg/ONNX Runtime stack, which "
        "currently supports Python 3.11, 3.12, or 3.13.\n\n"
        f"Detected: {sys.version.split()[0]}"
    )
    print(msg)
    show_error("Unsupported Python", msg)
    sys.exit(1)

try:
    import rembg  # noqa: F401
    import onnxruntime  # noqa: F401
    print("rembg and ONNX Runtime imported successfully.")
except ImportError as exc:
    msg = (
        "Failed to import the local background-removal dependencies.\n\n"
        f"Error: {exc}\n\n"
        "Run setup.bat again after installing Python 3.11, 3.12, or 3.13."
    )
    print(msg)
    show_error("Missing Dependency", msg)
    sys.exit(1)
except OSError as exc:
    msg = (
        "System error importing ONNX Runtime.\n\n"
        f"Error: {exc}\n\n"
        "Install the Microsoft Visual C++ Redistributable, then restart:\n"
        "https://aka.ms/vs/17/release/vc_redist.x64.exe"
    )
    print(msg)
    show_error("Missing System Component", msg)
    sys.exit(1)

print("Dependencies OK.")
