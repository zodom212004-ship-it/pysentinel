import os
import shutil
from datetime import datetime


def disk_usage(path):
    usage = shutil.disk_usage(path)
    gb = 1024 ** 3
    return usage.total / gb, usage.used / gb, usage.free / gb


def folder_size(path):
    total = 0
    for root, dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


def largest_files(path, n):
    result = []
    for root, dirs, files in os.walk(path):
        for name in files:
            filepath = os.path.join(root, name)
            try:
                result.append((os.path.getsize(filepath), filepath))
            except OSError:
                pass
    result.sort(reverse=True)
    return result[:n]


def human_size(num_bytes):
    for unit in ["B", "KB", "MB", "GB"]:
        if num_bytes < 1024:
            return f"{num_bytes:.1f} {unit}"
        num_bytes /= 1024
    return f"{num_bytes:.1f} TB"


def main():
    folder = input("Folder to scan (Enter = current): ").strip().strip('"') or "."
    if not os.path.isdir(folder):
        print("Sorry, ye folder exist nahi karta.")
        return

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total, used, free = disk_usage(folder)
    free_percent = free / total * 100
    size = human_size(folder_size(folder))

    print(f"\n=== System Health Report ({now}) ===")
    print(f"Disk: total {total:.1f} GB | used {used:.1f} GB | free {free:.1f} GB")
    print(f"Folder size: {size}")
    print("Top 5 largest files:")
    for file_size, filepath in largest_files(folder, 5):
        print(f"  {human_size(file_size):>10}  {filepath}")

    with open("health_log.txt", "a", encoding="utf-8") as log:
        log.write(f"{now} | free {free_percent:.1f}% | {folder} = {size}\n")


if __name__ == "__main__":
    main()