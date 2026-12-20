import json
import time
from pathlib import Path

import httpx

from src.config import settings


RAW = Path(settings.data_dir)
URL = "https://api.github.com/graphql"

QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    discussions(first: 50, after: $cursor,
                orderBy: {field: CREATED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number title url body createdAt
        category { name }
        answer { body url createdAt }
      }
    }
  }
}
"""


def post(client: httpx.Client, variables: dict) -> dict:
    for attempt in range(5):
        resp = client.post(URL, json={"query": QUERY, "variables": variables})
        if resp.status_code in (502, 503, 504):
            time.sleep(2 ** attempt)
            continue
        resp.raise_for_status()
        data = resp.json()
        if "errors" in data:
            raise RuntimeError(data["errors"])
        return data
    raise RuntimeError("GitHub API kept failing")


def main() -> None:
    cutoff = json.loads((RAW / "version_info.json").read_text())["tag_date"]
    owner, name = settings.fastapi_repo.split("/")
    headers = {"Authorization": f"Bearer {settings.github_token}"}

    kept, cursor, scanned = [], None, 0
    with httpx.Client(headers=headers, timeout=60) as client:
        while len(kept) < settings.max_discussions:
            data = post(client, {"owner": owner, "name": name, "cursor": cursor})
            page = data["data"]["repository"]["discussions"]
            for d in page["nodes"]:
                scanned += 1
                # Same version only: skip anything created after the tag
                if d["createdAt"] > cutoff:
                    continue
                # Need an accepted answer
                if not d["answer"]:
                    continue
                kept.append(d)
                if len(kept) >= settings.max_discussions:
                    break
            print(f"scanned={scanned} kept={len(kept)}")
            if not page["pageInfo"]["hasNextPage"]:
                break
            cursor = page["pageInfo"]["endCursor"]

    out = RAW / "discussions_all.jsonl"
    out.write_text("\n".join(json.dumps(d) for d in kept))
    print(f"Saved {len(kept)} answered discussions to {out}")


if __name__ == "__main__":
    main()