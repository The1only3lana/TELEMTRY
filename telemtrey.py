from datetime import datetime, timedelta
import os
import platform
import socket
import time
import psutil


def bytes_to_gb(bytes_val: int) -> float:
    return round(bytes_val / (1024**3), 2)


def get_system_info() -> dict:
    """Collect static hardware and OS details with error handling."""
    info = {
        "hostname": "Unavailable",
        "os": "Unavailable",
        "architecture": "Unavailable",
        "cpu_cores_physical": "N/A",
        "cpu_cores_logical": "N/A",
        "total_ram_gb": "N/A",
        "total_disk_gb": "N/A",
    }

    try:
        info["hostname"] = socket.gethostname()
    except Exception:
        pass

    try:
        info["os"] = f"{platform.system()} {platform.release()}"
        info["architecture"] = platform.machine()
    except Exception:
        pass

    try:
        info["cpu_cores_physical"] = psutil.cpu_count(logical=False) or "N/A"
        info["cpu_cores_logical"] = psutil.cpu_count(logical=True) or "N/A"
    except Exception:
        pass

    try:
        info["total_ram_gb"] = bytes_to_gb(psutil.virtual_memory().total)
    except Exception:
        pass

    try:
        root_path = os.path.abspath(os.sep)
        info["total_disk_gb"] = bytes_to_gb(psutil.disk_usage(root_path).total)
    except Exception:
        pass

    return info


def get_uptime() -> str:
    """Return formatted system uptime."""
    try:
        boot_time = psutil.boot_time()
        uptime_seconds = int(time.time() - boot_time)
        return str(timedelta(seconds=uptime_seconds))
    except Exception:
        return "Unavailable"


def get_top_processes(limit: int = 3) -> list:
    """Return top memory-consuming processes."""
    processes = []
    try:
        for proc in psutil.process_iter(["pid", "name", "memory_percent"]):
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        processes.sort(key=lambda p: p.get("memory_percent") or 0, reverse=True)
    except Exception:
        pass
    return processes[:limit]


def collect_telemetry() -> dict:
    """Collect a snapshot of current CPU, RAM, Disk, and Uptime metrics."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    root_path = os.path.abspath(os.sep)

    try:
        cpu_pct = psutil.cpu_percent(interval=0.2)
    except Exception:
        cpu_pct = 0.0

    try:
        ram = psutil.virtual_memory()
        ram_pct = ram.percent
        ram_used = bytes_to_gb(ram.used)
        ram_total = bytes_to_gb(ram.total)
    except Exception:
        ram_pct, ram_used, ram_total = 0.0, 0.0, 0.0

    try:
        disk = psutil.disk_usage(root_path)
        disk_pct = disk.percent
        disk_used = bytes_to_gb(disk.used)
        disk_total = bytes_to_gb(disk.total)
    except Exception:
        disk_pct, disk_used, disk_total = 0.0, 0.0, 0.0

    return {
        "timestamp": timestamp,
        "uptime": get_uptime(),
        "cpu_percent": cpu_pct,
        "ram_percent": ram_pct,
        "ram_used_gb": ram_used,
        "ram_total_gb": ram_total,
        "disk_percent": disk_pct,
        "disk_used_gb": disk_used,
        "disk_total_gb": disk_total,
        "top_processes": get_top_processes(3),
    }