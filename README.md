# PySentinel - Week 1: System Health Snapshot

A Python script (standard library only) that reports disk space,
folder size and the top 5 largest files, and logs every run.

## Run
python monitor.py

## Sample output
```
=== System Health Report (2026-12-26 10:31:37) ===
Disk: total 309.9 GB | used 209.3 GB | free 100.6 GB
Folder size: 8.8 MB
Top 5 largest files:
      5.0 MB  demo\video.mp4
      2.0 MB  demo\photo.jpg
      1.0 MB  demo\notes.pdf
    500.0 KB  demo\data.csv
    300.0 KB  demo\song.mp3
```

## Week 2: Configurable Checks

Each check is a class that returns OK, WARN or FAIL.
Thresholds and folders are set in config.json.

Run checks:      python main.py
Failure summary: python main.py --summary

Change "folders" in config.json to the folder you want to watch.

## Week 3: Website Uptime Checks

Checks each site in config.json and logs results to uptime.csv.

Install:       python -m pip install -r requirements.txt
Run checks:    python main.py
Uptime report: python main.py --report


## Week 4: Monitoring, Alerts and Tests

Features: watch mode, alerts after 2 failures in a row,
recovery messages, alerts.log and an auto-refreshing status.html.

Watch mode: python main.py watch --every 60  (Ctrl+C to stop)
Run tests:  python -m pytest

Config options (config.json): folders, sites, min_free_percent,
max_folder_mb, max_file_mb, slow_ms

![Terminal](screenshots/terminal.png)
![Status page](screenshots/status.png)


## Internship

This project was built during the remote [Python internship](https://www.skill-me-intern.in/internships/python?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe Python internship](https://img.shields.io/static/v1?label=SkillMe&message=Python%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=4534)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=4534
