from physics.bow import lbs_to_newtons, inches_to_meters, stored_bow_energy, launch_velocity

def test_lbs_to_newtons():
    assert abs(lbs_to_newtons(1) - 4.44822) < 1e-5

def test_inches_to_meters():
    assert abs(inches_to_meters(10) - 0.254) < 1e-5

def test_stored_bow_energy_positive():
    energy = stored_bow_energy(45, 28)
    assert energy > 0

def test_launch_velocity_positive():
    velocity = launch_velocity(45, 28, 0.025, efficiency=0.8)
    assert velocity > 0