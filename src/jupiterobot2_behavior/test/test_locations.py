import math
import os

import pytest

from jupiterobot2_behavior.locations import Location, LocationBook

CONFIG = os.path.join(os.path.dirname(__file__), '..', 'config', 'locations.yaml')


@pytest.fixture
def book():
    return LocationBook.from_yaml(CONFIG)


def test_config_loads(book):
    assert {'home', 'kitchen', 'living room', 'bedroom', 'study room'} <= set(book.names())


@pytest.mark.parametrize('sentence,expected', [
    ('go to the kitchen', 'kitchen'),
    ('Please go to the Living Room!', 'living room'),
    ('studyroom please', 'study room'),
    ('take this to the bedroom now', 'bedroom'),
    ('go back to base', 'home'),
])
def test_match(book, sentence, expected):
    assert book.match(sentence).name == expected


@pytest.mark.parametrize('sentence', ['', 'hello robot', 'kitchenette', 'bed'])
def test_no_match(book, sentence):
    assert book.match(sentence) is None


def test_get_alias_and_unknown(book):
    assert book.get('Lounge').name == 'living room'
    with pytest.raises(KeyError):
        book.get('garage')


def test_quaternion():
    for yaw in (0.0, 90.0, 270.0, -45.0):
        x, y, z, w = Location('a', 0, 0, yaw).quaternion()
        assert (x, y) == (0.0, 0.0)
        assert math.isclose(z * z + w * w, 1.0)
        assert math.isclose(math.degrees(2 * math.atan2(z, w)) % 360, yaw % 360, abs_tol=1e-9)


def test_bad_alias():
    with pytest.raises(ValueError):
        LocationBook({'home': Location('home', 0, 0)}, {'base': 'garage'})
