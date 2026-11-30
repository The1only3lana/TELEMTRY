import time
from analyzer import evaluate_health
from config import load_config, save_config
from logger import calculate_statistics, log_telemetry
from telemetry import collect_telemetry, get_system_info
from ui import clear_screen, display_dashboard, display_statistics, display_system_info


def run_live_monitor(config: dict, alert_history: list) -> None:
    """Continuously collect, display, and log telemetry until user presses Ctrl+C."""
    interval = config["refresh_interval"]
    try:
        while True:
            data = collect_telemetry()
            health = evaluate_health(data, config)
            alert_history.extend(health["alerts"])
            log_telemetry(data)
            display_dashboard(data, health, interval, alert_history)
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nStopped live monitoring.")
        time.sleep(0.5)


def configure_settings(config: dict) -> None:
    """Interactive menu to adjust thresholds and refresh interval."""
    clear_screen()
    print("=== CONFIGURATION ===")
    print(f"1. Refresh Interval (Current: {config['refresh_interval']}s)")
    print(f"2. CPU Thresholds   (Warn: {config['thresholds']['cpu']['warning']}%, Crit: {config['thresholds']['cpu']['critical']}%)")
    print(f"3. RAM Thresholds   (Warn: {config['thresholds']['ram']['warning']}%, Crit: {config['thresholds']['ram']['critical']}%)")
    print(f"4. Disk Thresholds  (Warn: {config['thresholds']['disk']['warning']}%, Crit: {config['thresholds']['disk']['critical']}%)")
    print("5. Back to Main Menu")

    choice = input("\nSelect setting to modify (1-5): ").strip()
    try:
        if choice == "1":
            val = float(input("Enter new refresh interval in seconds (min 0.5): "))
            if val >= 0.5:
                config["refresh_interval"] = val
            else:
                print("Interval must be at least 0.5 seconds.")
        elif choice in ("2", "3", "4"):
            key_map = {"2": "cpu", "3": "ram", "4": "disk"}
            metric = key_map[choice]
            warn = float(input(f"Enter {metric.upper()} Warning threshold (0-100): "))
            crit = float(input(f"Enter {metric.upper()} Critical threshold (0-100): "))
            if 0 <= warn < crit <= 100:
                config["thresholds"][metric]["warning"] = warn
                config["thresholds"][metric]["critical"] = crit
            else:
                print("Invalid range: ensure 0 <= Warning < Critical <= 100.")
        elif choice == "5":
            return
        else:
            print("Invalid selection.")
            time.sleep(1)
            return

        if save_config(config):
            print("Settings saved successfully.")
    except ValueError:
        print("Invalid numeric input.")
    time.sleep(1.2)


def main() -> None:
    config = load_config()
    alert_history = []

    while True:
        clear_screen()
        print("==========================================")
        print("   PYTHON SYSTEM HEALTH & TELEMETRY CLI   ")
        print("==========================================")
        print("1. Start Live Telemetry Monitor")
        print("2. View System Information")
        print("3. View Historical Statistics (Min/Max/Avg)")
        print("4. Configure Thresholds & Interval")
        print("5. Exit")

        choice = input("\nEnter your choice (1-5): ").strip()

        if choice == "1":
            run_live_monitor(config, alert_history)
        elif choice == "2":
            display_system_info(get_system_info())
        elif choice == "3":
            display_statistics(calculate_statistics())
        elif choice == "4":
            configure_settings(config)
        elif choice == "5":
            print("Exiting System Monitor.")
            break
        else:
            print("Invalid option. Please choose 1-5.")
            time.sleep(1)


if __name__ == "__main__":
    main()