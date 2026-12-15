import csv
import json
from dataclasses import dataclass


@dataclass
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 0


def _build(record):
    process = Process(
        pid=str(record["pid"]).strip(),
        arrival=int(record["arrival"]),
        burst=int(record["burst"]),
        priority=int(record.get("priority", 0) or 0),
    )
    if process.arrival < 0:
        raise ValueError(f"{process.pid}: arrival time cannot be negative")
    if process.burst <= 0:
        raise ValueError(f"{process.pid}: burst time must be greater than 0")
    return process


def load_csv(path):
    with open(path, newline="", encoding="utf-8") as file:
        return [_build(row) for row in csv.DictReader(file)]


def load_json(path):
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    records = data["processes"] if isinstance(data, dict) else data
    return [_build(record) for record in records]


def load_processes(path):
    lowered = path.lower()
    if lowered.endswith(".csv"):
        processes = load_csv(path)
    elif lowered.endswith(".json"):
        processes = load_json(path)
    else:
        raise ValueError("Input file must be .csv or .json")
    if not processes:
        raise ValueError("Input file contains no processes")
    pids = [p.pid for p in processes]
    if len(pids) != len(set(pids)):
        raise ValueError("Duplicate process IDs found")
    return sorted(processes, key=lambda p: (p.arrival, p.pid))