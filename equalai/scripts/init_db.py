"""Create the local SQLite schema. Safe to run more than once."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app


if __name__ == "__main__":
    app = create_app()
    print(f"Database ready: {app.config['DATABASE']}")
