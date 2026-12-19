"""Execute all notebooks and update README results."""

from pathlib import Path
import os

import nbformat
from nbclient import NotebookClient

from generate_report import generate


ROOT = Path(__file__).resolve().parent

os.chdir(ROOT)

(ROOT / "reports").mkdir(exist_ok=True)

for name in [
    "tmdb_5000_movies.csv",
    "tmdb_5000_credits.csv"
]:
    if not (ROOT / "data/raw" / name).is_file():
        raise FileNotFoundError(
            f"Download {name} from the Kaggle dataset "
            "into data/raw."
        )

for path in sorted(
    (ROOT / "notebooks").glob("0*.ipynb")
):
    print(f"Running {path.name}...", flush=True)

    nb = nbformat.read(path, as_version=4)

    client = NotebookClient(
        nb,
        timeout=3600,
        kernel_name="python3",
        resources={
            "metadata": {"path": str(ROOT)}
        }
    )

    client.execute()

    nbformat.write(nb, path)

    print(f"Completed {path.name}", flush=True)

generate(ROOT)
