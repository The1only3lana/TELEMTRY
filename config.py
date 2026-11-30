import json
import os

CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "refresh_interval": 2.0,
    "thresholds": {
        "cpu": {"warning": 70.0, "critical": 90.0},
        "ram": {"warning": 75.0, "critical": 90.0},
        "disk": {"warning": 80.0, "critical": 95.0},
    },
}


def load_config() -> dict:
    """Load configuration from JSON, or create default if missing/corrupt."""
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Merge with defaults in case keys are missing
            config = DEFAULT_CONFIG.copy()
            config.update(data)
            return config
    except (json.JSONDecodeError, OSError):
        return DEFAULT_CONFIG.copy()


def save_config(config: dict) -> bool:
    """Save configuration dictionary to JSON file."""
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4)
        return True
    except OSError as e:
        print(f"Error saving configuration: {e}")
        return False