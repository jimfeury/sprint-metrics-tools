# sprint-metrics-tools

A small command-line tool that reads a sprint ticket CSV and prints:

- velocity per sprint (story points on completed tickets)
- carryover (story points still unfinished in that sprint)
- average cycle time for completed tickets

Cycle time is the number of calendar days from the start date through the done date, inclusive. A ticket started and finished on the same day counts as 1 day.

Blank story points are treated as zero and listed at the end of the report. The sample data is fictional.

## Requirements

Python 3.9 or later. No third-party packages are needed.

## Usage

```bash
python3 sprint_metrics.py sample_data.csv
```

## CSV format

The file must have a header row with these columns:

`sprint,ticket_id,title,status,story_points,start_date,done_date,assignee`

Dates should use `YYYY-MM-DD` format. Completed tickets should use a status of `Done` or `Closed`.

## Tests

```bash
python3 -m unittest test_sprint_metrics.py
```

## Attribution

Specified and reviewed by Jim Feury; code drafted with AI assistance.

This is a practice project used to review changes the way a technical program manager would review a teammate's pull request.
