#!/usr/bin/env python3
"""Summarize a sprint ticket CSV.

Prints velocity per sprint, carryover (unfinished points),
and average cycle time for completed tickets.
"""

import argparse
import csv
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

REQUIRED_COLUMNS = (
    "sprint",
    "ticket_id",
    "title",
    "status",
    "story_points",
    "start_date",
    "done_date",
    "assignee",
)

DONE_STATUSES = {"done", "closed"}


def load_rows(csv_path):
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = [col for col in REQUIRED_COLUMNS if col not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"CSV is missing required columns: {', '.join(missing)}")
        return list(reader)


def parse_points(value):
    raw = str(value).strip()
    if raw == "":
        return None
    return int(raw)


def is_done(row):
    return row["status"].strip().lower() in DONE_STATUSES


def cycle_time_days(start_date, done_date):
    start = datetime.strptime(start_date.strip(), "%Y-%m-%d")
    done = datetime.strptime(done_date.strip(), "%Y-%m-%d")
    return (done - start).days + 1


def ticket_cycle_time(row):
    if not is_done(row):
        return None
    start = row["start_date"].strip()
    done = row["done_date"].strip()
    if not start or not done:
        return None
    try:
        return cycle_time_days(start, done)
    except ValueError:
        return None


def summarize_sprints(rows):
    stats = defaultdict(lambda: {"velocity": 0, "carryover": 0, "cycle_times": []})
    blank_points = []
    for row in rows:
        sprint = row["sprint"].strip()
        points = parse_points(row["story_points"])
        if points is None:
            blank_points.append(row["ticket_id"].strip() or "(blank id)")
            points = 0
        if is_done(row):
            stats[sprint]["velocity"] += points
        else:
            stats[sprint]["carryover"] += points
        days = ticket_cycle_time(row)
        if days is not None:
            stats[sprint]["cycle_times"].append(days)
    return stats, blank_points


def average(values):
    if not values:
        return None
    return sum(values) / len(values)


def format_days(value):
    if value is None:
        return "n/a"
    if value == int(value):
        return f"{int(value)}.0 days"
    return f"{value:.2f} days"


def health_cycle_time(row):
    if not is_done(row):
        return None
    start = row["start_date"].strip()
    done = row["done_date"].strip()
    if not start or not done:
        return None
    start_day = datetime.strptime(start, "%Y-%m-%d")
    done_day = datetime.strptime(done, "%Y-%m-%d")
    return (done_day - start_day).days


def build_health_report(rows):
    stats = defaultdict(lambda: {"velocity": 0, "carryover": 0, "cycle_times": []})
    for x in rows:
        pts = int(str(x["story_points"]).replace(",", "").strip())
        sprint = x["sprint"].strip()
        if is_done(x):
            stats[sprint]["velocity"] += pts
        else:
            stats[sprint]["carryover"] += pts
        days = health_cycle_time(x)
        if days is not None:
            stats[sprint]["cycle_times"].append(days)
    report = []
    for sprint in sorted(stats):
        data = stats[sprint]
        total = data["velocity"] + data["carryover"]
        share = (data["carryover"] / total) if total else 0
        health = "On Track" if share <= 0.20 else "At Risk"
        report.append(
            {
                "sprint": sprint,
                "velocity": data["velocity"],
                "carryover": data["carryover"],
                "avg_cycle_time": average(data["cycle_times"]),
                "health": health,
            }
        )
    return report


def export_health_report(report, out_path):
    path = Path("sprint_health.csv")
    fieldnames = ["sprint", "velocity", "carryover", "avg_cycle_time", "health"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in report:
            writer.writerow(row)
    return str(path)


def print_health_report(report, out=sys.stdout):
    print("Sprint health:", file=out)
    print(file=out)
    for row in report:
        print(f"{row['sprint']}: {row['health']}", file=out)
        print(f"  Velocity: {row['velocity']}", file=out)
        print(f"  Carryover: {row['carryover']}", file=out)
        print(f"  Average cycle time: {format_days(row['avg_cycle_time'])}", file=out)
        print(file=out)


def print_report(rows, out=sys.stdout):
    stats, blank_points = summarize_sprints(rows)
    all_times = []
    for sprint in sorted(stats):
        data = stats[sprint]
        all_times.extend(data["cycle_times"])
        print(f"{sprint}:", file=out)
        print(f"  Velocity: {data['velocity']}", file=out)
        print(f"  Carryover: {data['carryover']}", file=out)
        print(f"  Average cycle time: {format_days(average(data['cycle_times']))}", file=out)
        print(file=out)
    print(f"Overall average cycle time: {format_days(average(all_times))}", file=out)
    if blank_points:
        print("Tickets with blank story points: " + ", ".join(blank_points), file=out)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Print velocity, carryover, and average cycle time by sprint."
    )
    parser.add_argument("csv_path", help="Path to the sprint ticket CSV file")
    parser.add_argument(
        "--health",
        action="store_true",
        help="Also print a sprint health report (On Track or At Risk)",
    )
    parser.add_argument(
        "--export",
        metavar="PATH",
        help="Write the sprint health report to this CSV path",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    rows = load_rows(args.csv_path)
    print_report(rows)
    if args.health or args.export:
        report = build_health_report(rows)
        if args.health:
            print(file=sys.stdout)
            print_health_report(report)
        if args.export:
            export_health_report(report, args.export)


if __name__ == "__main__":
    main()
