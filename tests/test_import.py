import sys
import os

# Add parent dir to path to allow importing without install
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    import google_antigravity
    print(f"Successfully imported google_antigravity package. Version: {getattr(google_antigravity, '__version__', 'unknown')}")
    
    from google_antigravity import login
    print("Successfully imported login function")
    
    from google_antigravity import Client
    print("Successfully imported Client class")
    
    print("Import verification passed!")
except ImportError as e:
    print(f"Import failed: {e}")
    sys.exit(1)
except Exception as e:
    print(f"Unexpected error: {e}")
    sys.exit(1)
