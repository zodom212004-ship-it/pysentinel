from datetime import datetime
from html import escape

COLORS = {"OK": "green", "WARN": "orange", "FAIL": "red"}


def write_status(results, path="status.html", refresh=60):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = ""
    for r in results:
        rows += (
            f"<tr><td>{escape(r['name'])}</td>"
            f"<td style='color:white;background:{COLORS[r['status']]}'>{r['status']}</td>"
            f"<td>{escape(r['detail'])}</td><td>{now}</td></tr>\n"
        )
    page = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="{refresh}">
<title>PySentinel Status</title>
<style>
body {{ font-family: sans-serif; margin: 30px; }}
table {{ border-collapse: collapse; }}
td, th {{ border: 1px solid #ccc; padding: 8px 14px; }}
</style>
</head>
<body>
<h1>PySentinel Status</h1>
<table>
<tr><th>Check</th><th>Status</th><th>Detail</th><th>Last checked</th></tr>
{rows}</table>
</body>
</html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)