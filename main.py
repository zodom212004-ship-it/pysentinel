import argparse
import csv
import json
import os
import time
import webbrowser
from datetime import datetime
from pathlib import Path

from alerts import AlertManager
from checks import DiskSpaceCheck, FolderSizeCheck, LargeFileCheck, WebsiteCheck
from config import load_config
from status_page import write_status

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


def uptime_stats(rows):
    up = sum(r["status"] != "FAIL" for r in rows)
    times = [int(r["response_ms"]) for r in rows if r["response_ms"]]
    average = sum(times) / len(times) if times else None
    return up / len(rows) * 100, average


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
        percent, average = uptime_stats(rows)
        avg = f"{average:.0f} ms" if average is not None else "no response"
        print(f"{url}: uptime {percent:.1f}% | average {avg}")


def run_once():
    results = []
    for check in build_checks(load_config()):
        r = check.run()
        results.append(r)
        print(f"{COLORS[r['status']]}[{r['status']}]{RESET} {r['name']}: {r['detail']}")
    save_history(results)
    return results


def watch(every):
    alerts = AlertManager()
    opened = False
    try:
        while True:
            print(f"\n--- {datetime.now():%H:%M:%S} ---")
            try:
                results = run_once()
            except ValueError:
                print("config.json mein galti hai, theek karke save karo.")
                time.sleep(every)
                continue
            for r in results:
                message = alerts.update(r["name"], r["status"])
                if message:
                    print(message)
            write_status(results, refresh=every)
            if not opened:
                webbrowser.open(Path("status.html").resolve().as_uri())
                opened = True
            time.sleep(every)
    except KeyboardInterrupt:
        print("\nPySentinel band ho gaya. Bye!")


def main():
    os.system("")  # Windows mein colours on karta hai
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", nargs="?", choices=["watch"])
    parser.add_argument("--every", type=int, default=60)
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()

    if args.summary:
        summary()
    elif args.report:
        report()
    elif args.mode == "watch":
        watch(args.every)
    else:
        run_once()


if __name__ == "__main__":
    main()