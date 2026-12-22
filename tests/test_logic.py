def calculate_fill_level(distance_cm, bin_depth_cm=30.0):
    if bin_depth_cm <= 0:
        raise ValueError("Bin depth must be positive")
    return max(0.0, min(100.0, 100.0 * (bin_depth_cm - distance_cm) / bin_depth_cm))

def test_empty_bin():
    assert calculate_fill_level(30) == 0

def test_half_full():
    assert calculate_fill_level(15) == 50

def test_full_bin():
    assert calculate_fill_level(0) == 100

def test_clamps_values():
    assert calculate_fill_level(40) == 0
    assert calculate_fill_level(-5) == 100
