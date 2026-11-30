def classify_metric(value: float, warning_thresh: float, critical_thresh: float) -> str:
    """Classify a numeric percentage into Normal, Warning, or Critical."""
    if value >= critical_thresh:
        return "CRITICAL"
    elif value >= warning_thresh:
        return "WARNING"
    return "NORMAL"


def evaluate_health(telemetry: dict, config: dict) -> dict:
    """Evaluate all metrics and return statuses and active alerts."""
    thresholds = config["thresholds"]

    cpu_status = classify_metric(
        telemetry["cpu_percent"],
        thresholds["cpu"]["warning"],
        thresholds["cpu"]["critical"],
    )
    ram_status = classify_metric(
        telemetry["ram_percent"],
        thresholds["ram"]["warning"],
        thresholds["ram"]["critical"],
    )
    disk_status = classify_metric(
        telemetry["disk_percent"],
        thresholds["disk"]["warning"],
        thresholds["disk"]["critical"],
    )

    alerts = []
    for name, val, status in [
        ("CPU", telemetry["cpu_percent"], cpu_status),
        ("RAM", telemetry["ram_percent"], ram_status),
        ("Disk", telemetry["disk_percent"], disk_status),
    ]:
        if status in ("WARNING", "CRITICAL"):
            alerts.append(f"[{telemetry['timestamp']}] {status}: {name} usage at {val}%")

    return {
        "cpu_status": cpu_status,
        "ram_status": ram_status,
        "disk_status": disk_status,
        "alerts": alerts,
    }