from unittest.mock import patch

import requests

from alerts import AlertManager
from checks import FolderSizeCheck, WebsiteCheck
from main import uptime_stats


def test_threshold(tmp_path):
    (tmp_path / "big.bin").write_bytes(b"0" * 2 * 1024 * 1024)
    assert FolderSizeCheck(str(tmp_path), 1).run()["status"] == "FAIL"
    assert FolderSizeCheck(str(tmp_path), 10).run()["status"] == "OK"


def test_alert_after_two_failures(tmp_path):
    alerts = AlertManager(log_file=tmp_path / "alerts.log")
    assert alerts.update("site", "FAIL") is None
    assert alerts.update("site", "FAIL").startswith("ALERT")
    assert alerts.update("site", "OK").startswith("RECOVERED")


def test_uptime_maths():
    rows = [
        {"status": "OK", "response_ms": "100"},
        {"status": "FAIL", "response_ms": ""},
    ]
    assert uptime_stats(rows) == (50.0, 100.0)


def test_website_failure(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    error = requests.exceptions.ConnectionError
    with patch("checks.requests.get", side_effect=error):
        result = WebsiteCheck("https://example.com", 2000).run()
    assert result["status"] == "FAIL"
    assert result["detail"] == "could not connect"