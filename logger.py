import csv
import os

LOG_FILE = "telemetry_log.csv"
CSV_HEADERS = ["timestamp", "cpu_percent", "ram_percent", "disk_percent"]


def log_telemetry(telemetry: dict) -> None:
    """Append a telemetry reading to the CSV log file."""
    file_exists = os.path.exists(LOG_FILE)
    try:
        with open(LOG_FILE, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
            if not file_exists:
                writer.writeheader()
            writer.writerow({
                "timestamp": telemetry["timestamp"],
                "cpu_percent": telemetry["cpu_percent"],
                "ram_percent": telemetry["ram_percent"],
                "disk_percent": telemetry["disk_percent"],
            })
    except OSError as e:
        print(f"Logging error: {e}")


def calculate_statistics() -> dict | None:
    """Read CSV history and compute min, max, and average for CPU, RAM, and Disk."""
    if not os.path.exists(LOG_FILE):
        return None

    metrics = {"cpu_percent": [], "ram_percent": [], "disk_percent": []}

    try:
        with open(LOG_FILE, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                for key in metrics:
                    try:
                        metrics[key].append(float(row[key]))
                    except (ValueError, KeyError):
                        continue
    except OSError:
        return None

    if not metrics["cpu_percent"]:
        return None

    stats = {"count": len(metrics["cpu_percent"])}
    for key, values in metrics.items():
        stats[key] = {
            "min": round(min(values), 2),
            "max": round(max(values), 2),
            "avg": round(sum(values) / len(values), 2),
        }
    return stats