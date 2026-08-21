import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from topmovie.service.seed_service import seed_top30  # noqa: E402


if __name__ == "__main__":
    seed_top30()
