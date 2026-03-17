from physics.materials import get_material

GRAINS_TO_KG = 0.00006479891
GRAMS_TO_KG = 0.001


def grains_to_kg(grains: float) -> float:
    return grains * GRAINS_TO_KG


def grams_to_kg(grams: float) -> float:
    return grams * GRAMS_TO_KG


def kg_to_grams(kg: float) -> float:
    return kg / GRAMS_TO_KG


def kg_to_grains(kg: float) -> float:
    return kg / GRAINS_TO_KG


def kinetic_energy(mass_kg: float, velocity_mps: float) -> float:
    return 0.5 * mass_kg * velocity_mps ** 2


def momentum(mass_kg: float, velocity_mps: float) -> float:
    return mass_kg * velocity_mps


def adjusted_mass_for_material(base_mass_kg: float, material_name: str) -> float:
    material = get_material(material_name)
    factor = material["efficiency_factor"]
    return base_mass_kg / factor