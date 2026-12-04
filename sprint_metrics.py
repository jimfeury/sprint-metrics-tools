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
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    rows = load_rows(args.csv_path)
    print_report(rows)


if __name__ == "__main__":
    main()
