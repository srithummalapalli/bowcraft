from physics.trajectory import simulate_trajectory, max_height, horizontal_range


def test_simulate_trajectory_returns_points():
    xs, ys, zs, flight_time = simulate_trajectory(50, 10)
    assert len(xs) > 0
    assert len(ys) > 0
    assert len(zs) > 0
    assert flight_time >= 0


def test_max_height_positive():
    assert max_height(50, 20) > 0


def test_horizontal_range_positive():
    assert horizontal_range(50, 20) > 0