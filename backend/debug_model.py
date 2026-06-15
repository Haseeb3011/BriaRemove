import traceback
import sys

try:
    print("Importing bg_remover...")
    from bg_remover import bg_remover
    print("Attempting to load model...")
    bg_remover.load_model()
    print(f"Model loaded successfully: {bg_remover.status()}")
except Exception:
    print("FAILED to load model.")
    traceback.print_exc()
