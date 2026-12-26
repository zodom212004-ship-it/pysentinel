import json
import os
import sys
from datetime import datetime

from checks import DiskSpaceCheck, FolderSizeCheck, LargeFileCheck
from config import load_config

HISTORY = "history.json"
COLORS = {"OK": "\033[92m", "WARN": "\033[93m", "FAIL": "\033[91m"}
RESET = "\033[0m"


def build_checks(config):
    checks = [DiskSpaceCheck(config["min_free_percent"])]
    for folder in config["folders"]:
        checks.append(FolderSizeCheck(folder, config["max_folder_mb"]))
        checks.append(LargeFileCheck(folder, config["max_file_mb"]))
    return checks


def load_history():
    try:
        with open(HISTORY, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_history(results):
    history = load_history()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history.append({"time": now, "results": results})
    with open(HISTORY, "w", encoding="utf-8") as f:
        json.dump(history[-50:], f, indent=2)


def summary():
    history = load_history()
    fails = {}
    for run in history:
        for r in run["results"]:
            fails.setdefault(r["name"], 0)
            if r["status"] == "FAIL":
                fails[r["name"]] += 1
    print(f"Runs saved: {len(history)}")
    for name, count in fails.items():
        print(f"{name}: failed {count} time(s)")


def main():
    os.system("")  # Windows mein colours on karta hai
    if "--summary" in sys.argv:
        summary()
        return

    results = []
    for check in build_checks(load_config()):
        r = check.run()
        results.append(r)
        print(f"{COLORS[r['status']]}[{r['status']}]{RESET} {r['name']}: {r['detail']}")
    save_history(results)


if __name__ == "__main__":
    main()