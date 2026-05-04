import json
import sys
import time
import urllib.request


def post_json(url: str, payload: dict) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    return json.loads(urllib.request.urlopen(req).read().decode("utf-8"))


def get_json(url: str) -> dict:
    return json.loads(urllib.request.urlopen(url).read().decode("utf-8"))


def main() -> None:
    import os

    base = os.getenv("BASE_URL", "http://127.0.0.1:8000")

    health = get_json(f"{base}/api/health")
    print("health:", health)

    task = post_json(
        f"{base}/api/run",
        {
            "content": "Please analyze this repo quickly and summarize key risks.",
            "context": "https://github.com/psf/requests",
        },
    )
    task_id = task["task_id"]
    print("task_id:", task_id)

    for _ in range(60):
        time.sleep(1)
        r = get_json(f"{base}/api/tasks/{task_id}")
        if r.get("status") != "running":
            print("status:", r.get("status"))
            if r.get("error"):
                print("error:", r["error"])
            result = r.get("result") or ""
            enc = sys.stdout.encoding or "utf-8"
            safe_preview = result[:400].encode(enc, errors="backslashreplace").decode(
                enc, errors="ignore"
            )
            print("result_preview:", safe_preview)
            return

    print("status: still running after 60s")


if __name__ == "__main__":
    main()

