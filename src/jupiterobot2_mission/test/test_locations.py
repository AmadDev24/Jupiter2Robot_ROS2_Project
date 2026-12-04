import math

from jupiterobot2_mission.locations import contains_any, match_location, yaw_to_quaternion

NAMES = ['kitchen', 'living_room', 'bedroom', 'study', 'home']


def test_yaw_to_quaternion_is_unit_and_correct():
    x, y, z, w = yaw_to_quaternion(90.0)
    assert (x, y) == (0.0, 0.0)
    assert math.isclose(z, math.sqrt(0.5))
    assert math.isclose(w, math.sqrt(0.5))
    assert math.isclose(z * z + w * w, 1.0)


def test_match_location():
    assert match_location('go to the living room please', NAMES) == 'living_room'
    assert match_location('Kitchen', NAMES) == 'kitchen'
    assert match_location('take me home', NAMES) == 'home'
    assert match_location('hello robot', NAMES) is None
    assert match_location('kitchenette', NAMES) is None  # whole words only


def test_contains_any():
    assert contains_any('ok stop now', ['stop', 'cancel'])
    assert not contains_any('bus stops here', ['stop'])
