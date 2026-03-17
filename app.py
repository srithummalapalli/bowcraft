import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import plotly.graph_objects as go

from physics.bow import launch_velocity, stored_bow_energy
from physics.arrow import grains_to_kg, grams_to_kg, kinetic_energy, momentum, adjusted_mass_for_material
from physics.trajectory import simulate_trajectory, max_height, horizontal_range
from physics.materials import get_material_names, get_material
from physics.presets import (
    get_bow_preset_names,
    get_bow_preset,
    save_setup,
    load_saved_setups,
    get_saved_setup_names,
    find_saved_setup
)

st.set_page_config(page_title="BowCraft Simulator", layout="wide")

st.title("BowCraft: Archery & Arrow Physics Simulator")
st.write("Version 4: saved presets, CSV export, and testable architecture.")


def convert_mass_to_kg(value: float, mass_unit: str) -> float:
    if mass_unit == "grains":
        return grains_to_kg(value)
    if mass_unit == "grams":
        return grams_to_kg(value)
    raise ValueError("mass_unit must be 'grains' or 'grams'")


def compute_setup(
    label,
    bow_type,
    draw_force_value,
    draw_length_value,
    arrow_mass_value,
    material_name,
    angle_deg,
    drag_coefficient,
    wind_drift,
    force_unit,
    length_unit,
    mass_unit
):
    bow_preset = get_bow_preset(bow_type)
    efficiency = bow_preset["efficiency"]

    base_mass_kg = convert_mass_to_kg(arrow_mass_value, mass_unit)
    effective_mass_kg = adjusted_mass_for_material(base_mass_kg, material_name)

    velocity = launch_velocity(
        draw_force_value,
        draw_length_value,
        effective_mass_kg,
        efficiency=efficiency,
        force_unit=force_unit,
        length_unit=length_unit
    )

    bow_energy = stored_bow_energy(
        draw_force_value,
        draw_length_value,
        force_unit=force_unit,
        length_unit=length_unit
    )

    transferred_energy = bow_energy * efficiency

    ke = kinetic_energy(effective_mass_kg, velocity)
    p = momentum(effective_mass_kg, velocity)

    xs, ys, zs, flight_time = simulate_trajectory(
        velocity,
        angle_deg,
        drag_coefficient=drag_coefficient,
        wind_drift=wind_drift
    )

    return {
        "label": label,
        "bow_type": bow_type,
        "bow_description": bow_preset["description"],
        "material": material_name,
        "material_description": get_material(material_name)["description"],
        "efficiency": efficiency,
        "velocity": velocity,
        "bow_energy": bow_energy,
        "transferred_energy": transferred_energy,
        "kinetic_energy": ke,
        "momentum": p,
        "xs": xs,
        "ys": ys,
        "zs": zs,
        "flight_time": flight_time,
        "max_height": max_height(velocity, angle_deg),
        "range": horizontal_range(velocity, angle_deg),
        "effective_mass_kg": effective_mass_kg,
        "angle_deg": angle_deg,
        "draw_force_value": draw_force_value,
        "draw_length_value": draw_length_value,
        "arrow_mass_value": arrow_mass_value,
        "force_unit": force_unit,
        "length_unit": length_unit,
        "mass_unit": mass_unit,
        "drag_coefficient": drag_coefficient,
        "wind_drift": wind_drift,
    }


def tuning_recommendation(result):
    recommendations = []

    if result["velocity"] > 85:
        recommendations.append("Very fast setup; good for flatter trajectories.")
    elif result["velocity"] > 65:
        recommendations.append("Balanced speed profile.")
    else:
        recommendations.append("Slower setup; consider reducing arrow mass or increasing bow force.")

    if result["momentum"] > 0.55:
        recommendations.append("High momentum; likely better for penetration and stability.")
    elif result["momentum"] > 0.40:
        recommendations.append("Moderate momentum profile.")
    else:
        recommendations.append("Lower momentum; consider heavier arrows for more impact stability.")

    if result["range"] > 180:
        recommendations.append("Excellent theoretical range.")
    elif result["range"] > 120:
        recommendations.append("Good range for a balanced setup.")
    else:
        recommendations.append("Limited range; increasing angle or launch speed may help.")

    return recommendations


def setup_to_save_dict(name, result):
    return {
        "name": name,
        "bow_type": result["bow_type"],
        "material": result["material"],
        "draw_force_value": result["draw_force_value"],
        "draw_length_value": result["draw_length_value"],
        "arrow_mass_value": result["arrow_mass_value"],
        "angle_deg": result["angle_deg"],
        "force_unit": result["force_unit"],
        "length_unit": result["length_unit"],
        "mass_unit": result["mass_unit"],
        "drag_coefficient": result["drag_coefficient"],
    }


materials = get_material_names()
bow_types = get_bow_preset_names()

saved_names = get_saved_setup_names()
selected_saved_name = None

st.sidebar.header("Saved Presets")
if saved_names:
    selected_saved_name = st.sidebar.selectbox("Load Saved Setup", ["None"] + saved_names)
else:
    st.sidebar.write("No saved setups yet.")
    selected_saved_name = "None"

loaded_setup = None
if selected_saved_name != "None":
    loaded_setup = find_saved_setup(selected_saved_name)

default_force_unit = loaded_setup["force_unit"] if loaded_setup else "lbs"
default_length_unit = loaded_setup["length_unit"] if loaded_setup else "in"
default_mass_unit = loaded_setup["mass_unit"] if loaded_setup else "grains"
default_drag = loaded_setup["drag_coefficient"] if loaded_setup else 0.01

st.sidebar.header("Global Settings")
force_unit = st.sidebar.selectbox("Force Unit", ["lbs", "N"], index=["lbs", "N"].index(default_force_unit))
length_unit = st.sidebar.selectbox("Draw Length Unit", ["in", "cm"], index=["in", "cm"].index(default_length_unit))
mass_unit = st.sidebar.selectbox("Arrow Mass Unit", ["grains", "grams"], index=["grains", "grams"].index(default_mass_unit))
drag_coeff = st.sidebar.slider("Drag Coefficient", 0.0, 0.05, float(default_drag), 0.005)
comparison_mode = st.sidebar.checkbox("Enable Comparison Mode")
wind_drift = st.sidebar.slider("Wind Drift", -2.0, 2.0, 0.0, 0.1)

st.sidebar.header("Setup A")
default_bow_type = loaded_setup["bow_type"] if loaded_setup else bow_types[1]
default_material = loaded_setup["material"] if loaded_setup else materials[0]
default_angle = int(loaded_setup["angle_deg"]) if loaded_setup else 10

bow_type_1 = st.sidebar.selectbox("Bow Type A", bow_types, index=bow_types.index(default_bow_type))

if force_unit == "lbs":
    default_force = int(loaded_setup["draw_force_value"]) if loaded_setup and loaded_setup["force_unit"] == "lbs" else 45
    draw_force_1 = st.sidebar.slider("Draw Force A (lbs)", 20, 80, default_force)
else:
    default_force = int(loaded_setup["draw_force_value"]) if loaded_setup and loaded_setup["force_unit"] == "N" else 200
    draw_force_1 = st.sidebar.slider("Draw Force A (N)", 90, 360, default_force)

if length_unit == "in":
    default_length = float(loaded_setup["draw_length_value"]) if loaded_setup and loaded_setup["length_unit"] == "in" else 28.0
    draw_length_1 = st.sidebar.slider("Draw Length A (in)", 20.0, 34.0, default_length)
else:
    default_length = float(loaded_setup["draw_length_value"]) if loaded_setup and loaded_setup["length_unit"] == "cm" else 71.0
    draw_length_1 = st.sidebar.slider("Draw Length A (cm)", 50.0, 86.0, default_length)

if mass_unit == "grains":
    default_mass = int(loaded_setup["arrow_mass_value"]) if loaded_setup and loaded_setup["mass_unit"] == "grains" else 400
    arrow_mass_1 = st.sidebar.slider("Arrow Mass A (grains)", 250, 700, default_mass)
else:
    default_mass = float(loaded_setup["arrow_mass_value"]) if loaded_setup and loaded_setup["mass_unit"] == "grams" else 26.0
    arrow_mass_1 = st.sidebar.slider("Arrow Mass A (grams)", 15.0, 45.0, default_mass)

material_1 = st.sidebar.selectbox("Arrow Material A", materials, index=materials.index(default_material))
angle_1 = st.sidebar.slider("Launch Angle A (degrees)", 0, 60, default_angle)

result_1 = compute_setup(
    label="A",
    bow_type=bow_type_1,
    draw_force_value=draw_force_1,
    draw_length_value=draw_length_1,
    arrow_mass_value=arrow_mass_1,
    material_name=material_1,
    angle_deg=angle_1,
    drag_coefficient=drag_coeff,
    wind_drift=wind_drift,
    force_unit=force_unit,
    length_unit=length_unit,
    mass_unit=mass_unit
)

save_name = st.sidebar.text_input("Preset Name")
if st.sidebar.button("Save Setup A"):
    if save_name.strip():
        save_setup(setup_to_save_dict(save_name.strip(), result_1))
        st.sidebar.success(f"Saved preset '{save_name.strip()}'.")
    else:
        st.sidebar.error("Enter a preset name first.")

result_2 = None

if comparison_mode:
    st.sidebar.header("Setup B")
    bow_type_2 = st.sidebar.selectbox("Bow Type B", bow_types, index=2 if len(bow_types) > 2 else 0)

    if force_unit == "lbs":
        draw_force_2 = st.sidebar.slider("Draw Force B (lbs)", 20, 80, 55)
    else:
        draw_force_2 = st.sidebar.slider("Draw Force B (N)", 90, 360, 245)

    if length_unit == "in":
        draw_length_2 = st.sidebar.slider("Draw Length B (in)", 20.0, 34.0, 29.0)
    else:
        draw_length_2 = st.sidebar.slider("Draw Length B (cm)", 50.0, 86.0, 74.0)

    if mass_unit == "grains":
        arrow_mass_2 = st.sidebar.slider("Arrow Mass B (grains)", 250, 700, 500)
    else:
        arrow_mass_2 = st.sidebar.slider("Arrow Mass B (grams)", 15.0, 45.0, 32.0)

    material_2 = st.sidebar.selectbox("Arrow Material B", materials, index=1)
    angle_2 = st.sidebar.slider("Launch Angle B (degrees)", 0, 60, 12)

    result_2 = compute_setup(
        label="B",
        bow_type=bow_type_2,
        draw_force_value=draw_force_2,
        draw_length_value=draw_length_2,
        arrow_mass_value=arrow_mass_2,
        material_name=material_2,
        angle_deg=angle_2,
        drag_coefficient=drag_coeff,
        wind_drift=wind_drift,
        force_unit=force_unit,
        length_unit=length_unit,
        mass_unit=mass_unit
    )


def render_result_section(title, result):
    st.subheader(title)

    c1, c2, c3 = st.columns(3)
    c1.metric(f"Launch Velocity {result['label']}", f"{result['velocity']:.2f} m/s")
    c2.metric(f"Kinetic Energy {result['label']}", f"{result['kinetic_energy']:.2f} J")
    c3.metric(f"Momentum {result['label']}", f"{result['momentum']:.3f} kg·m/s")

    c4, c5, c6 = st.columns(3)
    c4.metric(f"Stored Bow Energy {result['label']}", f"{result['bow_energy']:.2f} J")
    c5.metric(f"Transferred Energy {result['label']}", f"{result['transferred_energy']:.2f} J")
    c6.metric(f"Flight Time {result['label']}", f"{result['flight_time']:.2f} s")

    st.write(f"**Bow Type {result['label']}:** {result['bow_type']} — {result['bow_description']}")
    st.write(f"**Material {result['label']}:** {result['material']} — {result['material_description']}")
    st.write(f"**Estimated Max Height {result['label']}:** {result['max_height']:.2f} m")
    st.write(f"**Estimated Range {result['label']}:** {result['range']:.2f} m")

    st.write(f"**Tuning Recommendations {result['label']}:**")
    for rec in tuning_recommendation(result):
        st.write(f"- {rec}")


render_result_section("Setup A Results", result_1)

if result_2:
    render_result_section("Setup B Results", result_2)

    st.subheader("Comparison Summary")
    st.write(f"- **Velocity Difference (A - B):** {result_1['velocity'] - result_2['velocity']:.2f} m/s")
    st.write(f"- **Energy Difference (A - B):** {result_1['kinetic_energy'] - result_2['kinetic_energy']:.2f} J")
    st.write(f"- **Momentum Difference (A - B):** {result_1['momentum'] - result_2['momentum']:.3f} kg·m/s")
    st.write(f"- **Range Difference (A - B):** {result_1['range'] - result_2['range']:.2f} m")

st.subheader("3D Trajectory Visualization")

fig_3d = go.Figure()

fig_3d.add_trace(
    go.Scatter3d(
        x=result_1["xs"],
        y=result_1["ys"],
        z=result_1["zs"],
        mode="lines",
        name="Setup A"
    )
)

if result_2:
    fig_3d.add_trace(
        go.Scatter3d(
            x=result_2["xs"],
            y=result_2["ys"],
            z=result_2["zs"],
            mode="lines",
            name="Setup B"
        )
    )

fig_3d.update_layout(
    scene=dict(
        xaxis_title="Forward Distance (m)",
        yaxis_title="Lateral Drift (m)",
        zaxis_title="Height (m)"
    ),
    title="3D Arrow Trajectory",
    margin=dict(l=0, r=0, b=0, t=40)
)

st.plotly_chart(fig_3d, use_container_width=True)

st.subheader("Results Table")

rows = [
    {
        "Setup": result_1["label"],
        "Bow Type": result_1["bow_type"],
        "Material": result_1["material"],
        "Velocity (m/s)": round(result_1["velocity"], 2),
        "Kinetic Energy (J)": round(result_1["kinetic_energy"], 2),
        "Momentum (kg·m/s)": round(result_1["momentum"], 3),
        "Range (m)": round(result_1["range"], 2),
        "Max Height (m)": round(result_1["max_height"], 2),
    }
]

if result_2:
    rows.append({
        "Setup": result_2["label"],
        "Bow Type": result_2["bow_type"],
        "Material": result_2["material"],
        "Velocity (m/s)": round(result_2["velocity"], 2),
        "Kinetic Energy (J)": round(result_2["kinetic_energy"], 2),
        "Momentum (kg·m/s)": round(result_2["momentum"], 3),
        "Range (m)": round(result_2["range"], 2),
        "Max Height (m)": round(result_2["max_height"], 2),
    })

df = pd.DataFrame(rows)
st.dataframe(df, use_container_width=True)

csv_data = df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Results as CSV",
    data=csv_data,
    file_name="bowcraft_results.csv",
    mime="text/csv"
)