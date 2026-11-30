import os

# ANSI escape codes for status highlighting
COLORS = {
    "NORMAL": "\033[92m",    # Green
    "WARNING": "\033[93m",   # Yellow
    "CRITICAL": "\033[91m",  # Red
    "RESET": "\033[0m",
    "BOLD": "\033[1m",
}


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def make_bar(percent: float, width: int = 25) -> str:
    filled = int(width * min(max(percent, 0), 100) / 100)
    return f"[{'#' * filled}{'-' * (width - filled)}]"


def colorize(text: str, status: str) -> str:
    color = COLORS.get(status, "")
    return f"{color}{text}{COLORS['RESET']}"


def display_dashboard(telemetry: dict, health: dict, interval: float, alert_history: list) -> None:
    clear_screen()
    print(f"{COLORS['BOLD']}=== LIVE SYSTEM HEALTH & TELEMETRY MONITOR ==={COLORS['RESET']}")
    print(f"Timestamp: {telemetry['timestamp']}  |  Uptime: {telemetry['uptime']}")
    print(f"Refresh Interval: {interval}s  |  Press Ctrl+C to return to menu\n")

    rows = [
        ("CPU Usage", telemetry["cpu_percent"], "", health["cpu_status"]),
        (
            "RAM Usage",
            telemetry["ram_percent"],
            f"({telemetry['ram_used_gb']}/{telemetry['ram_total_gb']} GB)",
            health["ram_status"],
        ),
        (
            "Disk Usage",
            telemetry["disk_percent"],
            f"({telemetry['disk_used_gb']}/{telemetry['disk_total_gb']} GB)",
            health["disk_status"],
        ),
    ]

    for label, pct, detail, status in rows:
        bar = make_bar(pct)
        status_str = colorize(f"{status:<8}", status)
        print(f"{label:<12} {bar} {pct:>5.1f}%  {status_str}  {detail}")

    print("\n--- Top Memory Processes ---")
    for proc in telemetry.get("top_processes", []):
        mem = proc.get("memory_percent") or 0.0
        print(f"  PID {proc['pid']:<6} | {proc['name']:<22} | {mem:.1f}% RAM")

    if alert_history:
        print("\n--- Recent Alerts ---")
        for alert in alert_history[-3:]:
            print(f"  {colorize(alert, 'CRITICAL')}")


def display_system_info(info: dict) -> None:
    clear_screen()
    print(f"{COLORS['BOLD']}=== SYSTEM INFORMATION ==={COLORS['RESET']}\n")
    print(f"  Hostname:         {info['hostname']}")
    print(f"  Operating System: {info['os']} ({info['architecture']})")
    print(f"  Physical Cores:   {info['cpu_cores_physical']}")
    print(f"  Logical Cores:    {info['cpu_cores_logical']}")
    print(f"  Total RAM:        {info['total_ram_gb']} GB")
    print(f"  Total Disk Space: {info['total_disk_gb']} GB")
    input("\nPress Enter to return to the menu...")


def display_statistics(stats: dict | None) -> None:
    clear_screen()
    print(f"{COLORS['BOLD']}=== HISTORICAL TELEMETRY STATISTICS ==={COLORS['RESET']}\n")
    if not stats:
        print("No telemetry data logged yet. Run Live Monitoring first.")
    else:
        print(f"Total Logged Samples: {stats['count']}\n")
        print(f"{'Resource':<10} {'Min (%)':<10} {'Max (%)':<10} {'Avg (%)':<10}")
        print("-" * 42)
        for label, key in [("CPU", "cpu_percent"), ("RAM", "ram_percent"), ("Disk", "disk_percent")]:
            s = stats[key]
            print(f"{label:<10} {s['min']:<10} {s['max']:<10} {s['avg']:<10}")
    input("\nPress Enter to return to the menu...")