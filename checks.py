import csv
import os
from datetime import datetime

import requests

from monitor import disk_usage, folder_size, largest_files, human_size

MB = 1024 ** 2


class Check:
    def __init__(self, name):
        self.name = name

    def result(self, status, detail):
        return {"name": self.name, "status": status, "detail": detail}

    def run(self):
        raise NotImplementedError


class DiskSpaceCheck(Check):
    def __init__(self, min_free_percent):
        super().__init__("Disk space")
        self.min_free = min_free_percent

    def run(self):
        total, used, free = disk_usage(".")
        percent = free / total * 100
        if percent < self.min_free:
            status = "FAIL"
        elif percent < self.min_free + 10:
            status = "WARN"
        else:
            status = "OK"
        return self.result(status, f"{percent:.1f}% free")


class FolderSizeCheck(Check):
    def __init__(self, folder, max_mb):
        super().__init__(f"Folder size ({folder})")
        self.folder = folder
        self.limit = max_mb * MB

    def run(self):
        if not os.path.isdir(self.folder):
            return self.result("FAIL", "folder not found")
        size = folder_size(self.folder)
        if size > self.limit:
            status = "FAIL"
        elif size > self.limit * 0.8:
            status = "WARN"
        else:
            status = "OK"
        return self.result(status, human_size(size))


class LargeFileCheck(Check):
    def __init__(self, folder, max_mb):
        super().__init__(f"Large file ({folder})")
        self.folder = folder
        self.limit = max_mb * MB

    def run(self):
        if not os.path.isdir(self.folder):
            return self.result("FAIL", "folder not found")
        files = largest_files(self.folder, 1)
        if not files:
            return self.result("OK", "no files")
        size, path = files[0]
        if size > self.limit:
            status = "FAIL"
        elif size > self.limit * 0.8:
            status = "WARN"
        else:
            status = "OK"
        return self.result(status, f"{path} is {human_size(size)}")
    
class WebsiteCheck(Check): 
    def __init__(self, url, slow_ms):
        super().__init__(url)
        self.url = url
        self.slow_ms = slow_ms

    def run(self):
        code, ms = "", ""
        try:
            response = requests.get(self.url, timeout=5)
            code = response.status_code
            ms = round(response.elapsed.total_seconds() * 1000)
            if not 200 <= code < 300:
                status, detail = "FAIL", f"bad status {code}"
            elif ms > self.slow_ms:
                status, detail = "WARN", f"slow: {ms} ms"
            else:
                status, detail = "OK", f"{code} in {ms} ms"
        except requests.exceptions.Timeout:
            status, detail = "FAIL", "timed out"
        except requests.exceptions.ConnectionError:
            status, detail = "FAIL", "could not connect"
        except requests.exceptions.RequestException as e:
            status, detail = "FAIL", f"request error: {e}"
        self.save(code, ms, status)
        return self.result(status, detail)

    def save(self, code, ms, status):
        new_file = not os.path.exists("uptime.csv")
        with open("uptime.csv", "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if new_file:
                writer.writerow(["time", "url", "status_code", "response_ms", "status"])
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([now, self.url, code, ms, status])