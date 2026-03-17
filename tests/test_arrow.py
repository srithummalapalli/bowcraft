from physics.arrow import grains_to_kg, grams_to_kg, kinetic_energy, momentum

def test_grains_to_kg():
    assert grains_to_kg(100) > 0

def test_grams_to_kg():
    assert grams_to_kg(10) == 0.01

def test_kinetic_energy():
    ke = kinetic_energy(0.02, 50)
    assert ke == 25.0

def test_momentum():
    p = momentum(0.02, 50)
    assert p == 1.0