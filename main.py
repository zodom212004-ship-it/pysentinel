import csv
import json
import os
import sys
from datetime import datetime

from checks import DiskSpaceCheck, FolderSizeCheck, LargeFileCheck, WebsiteCheck
from config import load_config

HISTORY = "history.json"
COLORS = {"OK": "\033[92m", "WARN": "\033[93m", "FAIL": "\033[91m"}
RESET = "\033[0m"


def build_checks(config):
    checks = [DiskSpaceCheck(config["min_free_percent"])]
    for folder in config["folders"]:
        checks.append(FolderSizeCheck(folder, config["max_folder_mb"]))
        checks.append(LargeFileCheck(folder, config["max_file_mb"]))
    for url in config["sites"]:
        checks.append(WebsiteCheck(url, config["slow_ms"]))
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


def report():
    sites = {}
    try:
        with open("uptime.csv", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                sites.setdefault(row["url"], []).append(row)
    except FileNotFoundError:
        print("Abhi koi data nahi hai. Pehle python main.py chalao.")
        return
    for url, rows in sites.items():
        up = sum(r["status"] != "FAIL" for r in rows)
        times = [int(r["response_ms"]) for r in rows if r["response_ms"]]
        avg = f"{sum(times) / len(times):.0f} ms" if times else "no response"
        print(f"{url}: uptime {up / len(rows) * 100:.1f}% | average {avg}")


def main():
    os.system("")  # Windows mein colours on karta hai
    if "--summary" in sys.argv:
        summary()
        return
    if "--report" in sys.argv:
        report()
        return

    results = []
    for check in build_checks(load_config()):
        r = check.run()
        results.append(r)
        print(f"{COLORS[r['status']]}[{r['status']}]{RESET} {r['name']}: {r['detail']}")
    save_history(results)


if __name__ == "__main__":
    main()