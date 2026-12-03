"""Named locations: loading, matching spoken text, and pose maths.

Pure Python (no ROS imports) so it can be unit-tested without a ROS install.
"""
import math
import re
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import yaml


@dataclass(frozen=True)
class Location:
    name: str
    x: float
    y: float
    yaw_deg: float = 0.0

    def quaternion(self) -> Tuple[float, float, float, float]:
        """(x, y, z, w) quaternion for a rotation of yaw_deg about +z."""
        half = math.radians(self.yaw_deg) / 2.0
        return (0.0, 0.0, math.sin(half), math.cos(half))


class LocationBook:
    """Named locations plus aliases, loaded from config/locations.yaml."""

    def __init__(self, locations: Dict[str, Location], aliases: Optional[Dict[str, str]] = None):
        if not locations:
            raise ValueError('no locations defined')
        self.locations = {self._norm(k): v for k, v in locations.items()}
        self.aliases = {self._norm(k): self._norm(v) for k, v in (aliases or {}).items()}
        for alias, target in self.aliases.items():
            if target not in self.locations:
                raise ValueError(f"alias '{alias}' points to unknown location '{target}'")

    @staticmethod
    def _norm(text: str) -> str:
        return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', str(text).lower())).strip()

    @classmethod
    def from_yaml(cls, path: str) -> 'LocationBook':
        with open(path) as f:
            data = yaml.safe_load(f) or {}
        locations = {}
        for name, pose in (data.get('locations') or {}).items():
            locations[name] = Location(
                name=cls._norm(name),
                x=float(pose['x']),
                y=float(pose['y']),
                yaw_deg=float(pose.get('yaw', 0.0)),
            )
        return cls(locations, data.get('aliases') or {})

    def get(self, name: str) -> Location:
        key = self._norm(name)
        key = self.aliases.get(key, key)
        if key not in self.locations:
            raise KeyError(f"unknown location '{name}'. Known: {', '.join(sorted(self.locations))}")
        return self.locations[key]

    def match(self, sentence: str) -> Optional[Location]:
        """Find the location mentioned in a spoken sentence.

        Whole-word match; the longest name wins, so "living room" beats "room".
        Returns None if nothing matches.
        """
        text = f' {self._norm(sentence)} '
        candidates = list(self.locations.items()) + [
            (alias, self.locations[target]) for alias, target in self.aliases.items()]
        best = None
        for phrase, location in candidates:
            if f' {phrase} ' in text and (best is None or len(phrase) > len(best[0])):
                best = (phrase, location)
        return best[1] if best else None

    def names(self):
        return sorted(self.locations)
