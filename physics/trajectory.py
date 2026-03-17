import math

G = 9.81


def simulate_trajectory(
    velocity_mps: float,
    angle_deg: float,
    time_step: float = 0.01,
    max_time: float = 10.0,
    drag_coefficient: float = 0.0,
    wind_drift: float = 0.0
):
    """
    3D projectile simulation.

    x = forward distance
    y = lateral drift
    z = height

    wind_drift is a simple lateral acceleration term.
    """
    angle_rad = math.radians(angle_deg)

    vx = velocity_mps * math.cos(angle_rad)
    vz = velocity_mps * math.sin(angle_rad)
    vy = 0.0

    xs = []
    ys = []
    zs = []

    x = 0.0
    y = 0.0
    z = 0.0
    t = 0.0
    flight_time = 0.0

    while t <= max_time:
        xs.append(x)
        ys.append(y)
        zs.append(z)

        if z < 0 and t > 0:
            break

        speed = math.sqrt(vx ** 2 + vy ** 2 + vz ** 2)

        if drag_coefficient > 0 and speed > 0:
            drag_ax = -drag_coefficient * vx * speed
            drag_ay = -drag_coefficient * vy * speed
            drag_az = -drag_coefficient * vz * speed
        else:
            drag_ax = 0.0
            drag_ay = 0.0
            drag_az = 0.0

        ax = drag_ax
        ay = wind_drift + drag_ay
        az = -G + drag_az

        vx += ax * time_step
        vy += ay * time_step
        vz += az * time_step

        x += vx * time_step
        y += vy * time_step
        z += vz * time_step

        flight_time = t
        t += time_step

    return xs, ys, zs, flight_time


def max_height(velocity_mps: float, angle_deg: float) -> float:
    angle_rad = math.radians(angle_deg)
    vz = velocity_mps * math.sin(angle_rad)
    return (vz ** 2) / (2 * G)


def horizontal_range(velocity_mps: float, angle_deg: float) -> float:
    angle_rad = math.radians(angle_deg)
    return (velocity_mps ** 2 * math.sin(2 * angle_rad)) / G