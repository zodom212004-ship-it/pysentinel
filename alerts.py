from datetime import datetime


class AlertManager:
    def __init__(self, threshold=2, log_file="alerts.log"):
        self.threshold = threshold
        self.log_file = log_file
        self.fails = {}

    def update(self, name, status):
        if status == "FAIL":
            self.fails[name] = self.fails.get(name, 0) + 1
            if self.fails[name] == self.threshold:
                return self.log(f"ALERT: {name} failed {self.threshold} times in a row")
        elif self.fails.pop(name, 0) >= self.threshold:
            return self.log(f"RECOVERED: {name}")
        return None

    def log(self, message):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(f"{now} | {message}\n")
        return message