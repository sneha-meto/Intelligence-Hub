import json
import random
from pathlib import Path

from src.config import settings

RAW = Path(settings.data_dir)
EVAL = Path("eval")


def main() -> None:
    rows = [json.loads(l) for l in (RAW / "discussions_all.jsonl").read_text().splitlines()]

    # Keep only substantial discussions as test cases
    candidates = [r for r in rows if len(r["body"]) > 200 and len(r["answer"]["body"]) > 100]

    random.Random(settings.random_seed).shuffle(candidates)
    holdout = candidates[: settings.holdout_size]
    holdout_ids = {r["number"] for r in holdout}
    index_set = [r for r in rows if r["number"] not in holdout_ids]

    EVAL.mkdir(exist_ok=True)
    (EVAL / "holdout.jsonl").write_text("\n".join(json.dumps(r) for r in holdout))
    (RAW / "discussions_index.jsonl").write_text("\n".join(json.dumps(r) for r in index_set))
    print(f"Index set: {len(index_set)}  Hold-out: {len(holdout)}")


if __name__ == "__main__":
    main()