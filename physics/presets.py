import json
import os

BOW_PRESETS = {
    "Longbow": {
        "efficiency": 0.75,
        "description": "Traditional design with moderate energy transfer."
    },
    "Recurve": {
        "efficiency": 0.80,
        "description": "Balanced traditional-modern design with improved efficiency."
    },
    "Compound": {
        "efficiency": 0.88,
        "description": "Modern system with high energy transfer and performance."
    }
}

DATA_FILE = os.path.join("data", "saved_setups.json")


def get_bow_preset_names():
    return list(BOW_PRESETS.keys())


def get_bow_preset(name: str):
    if name not in BOW_PRESETS:
        raise ValueError(f"Unknown bow preset: {name}")
    return BOW_PRESETS[name]


def load_saved_setups():
    if not os.path.exists(DATA_FILE):
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return []


def save_setup(setup: dict):
    setups = load_saved_setups()
    setups.append(setup)

    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(setups, file, indent=2)


def get_saved_setup_names():
    return [setup["name"] for setup in load_saved_setups() if "name" in setup]


def find_saved_setup(name: str):
    setups = load_saved_setups()
    for setup in setups:
        if setup.get("name") == name:
            return setup
    return None