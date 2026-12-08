import subprocess
import sys
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent.parent
    app_path = root / "web" / "app.py"
    try:
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", str(app_path)],
            cwd=root,
            check=True,
        )
    except KeyboardInterrupt:
        print("\nStreamlit зупинено.")


if __name__ == "__main__":
    main()
