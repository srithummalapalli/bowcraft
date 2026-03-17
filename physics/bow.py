import math

LBS_TO_NEWTON = 4.44822
INCH_TO_METER = 0.0254
CM_TO_METER = 0.01


def lbs_to_newtons(force_lbs: float) -> float:
    return force_lbs * LBS_TO_NEWTON


def newtons_to_lbs(force_n: float) -> float:
    return force_n / LBS_TO_NEWTON


def inches_to_meters(length_inches: float) -> float:
    return length_inches * INCH_TO_METER


def cm_to_meters(length_cm: float) -> float:
    return length_cm * CM_TO_METER


def stored_bow_energy(
    draw_force_value: float,
    draw_length_value: float,
    force_unit: str = "lbs",
    length_unit: str = "in"
) -> float:
    if force_unit == "lbs":
        force_n = lbs_to_newtons(draw_force_value)
    elif force_unit == "N":
        force_n = draw_force_value
    else:
        raise ValueError("force_unit must be 'lbs' or 'N'.")

    if length_unit == "in":
        draw_length_m = inches_to_meters(draw_length_value)
    elif length_unit == "cm":
        draw_length_m = cm_to_meters(draw_length_value)
    else:
        raise ValueError("length_unit must be 'in' or 'cm'.")

    return 0.5 * force_n * draw_length_m


def arrow_energy(
    draw_force_value: float,
    draw_length_value: float,
    efficiency: float = 0.80,
    force_unit: str = "lbs",
    length_unit: str = "in"
) -> float:
    return stored_bow_energy(draw_force_value, draw_length_value, force_unit, length_unit) * efficiency


def launch_velocity(
    draw_force_value: float,
    draw_length_value: float,
    arrow_mass_kg: float,
    efficiency: float = 0.80,
    force_unit: str = "lbs",
    length_unit: str = "in"
) -> float:
    if arrow_mass_kg <= 0:
        raise ValueError("Arrow mass must be greater than 0 kg.")

    e_arrow = arrow_energy(
        draw_force_value,
        draw_length_value,
        efficiency,
        force_unit,
        length_unit
    )
    return math.sqrt((2 * e_arrow) / arrow_mass_kg)