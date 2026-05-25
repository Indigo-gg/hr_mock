"""Script to run the Lumina-Scholar Web UI."""

import subprocess
import sys
from pathlib import Path


def main():
    """Run the Streamlit app."""
    app_path = Path(__file__).parent / "src" / "lumina" / "web" / "app.py"

    print("Starting Lumina-Scholar Web UI...")
    print(f"App path: {app_path}")
    print("Open http://localhost:8501 in your browser")
    print()

    # Run streamlit
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        str(app_path),
        "--server.port", "8501",
        "--server.headless", "true",
    ])


if __name__ == "__main__":
    main()
