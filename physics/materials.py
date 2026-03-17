MATERIALS = {
    "Wood": {
        "density": 650,
        "efficiency_factor": 0.95,
        "description": "Traditional material with moderate density."
    },
    "Carbon": {
        "density": 1600,
        "efficiency_factor": 1.05,
        "description": "Lightweight and efficient modern arrow material."
    },
    "Aluminum": {
        "density": 2700,
        "efficiency_factor": 1.00,
        "description": "Consistent and durable with higher density."
    }
}

def get_material_names():
    return list(MATERIALS.keys())

def get_material(material_name: str):
    if material_name not in MATERIALS:
        raise ValueError(f"Unknown material: {material_name}")
    return MATERIALS[material_name]