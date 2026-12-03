"""Behaviour trees for Jupiter2.

voice_delivery
    Ask "Where should I go?", wait for a spoken location on /voice_commands,
    drive there with Nav2, announce arrival, repeat. Any failure (nothing
    understood, timeout, navigation failed) is announced and the loop restarts.

patrol
    Visit the locations in patrol_route in order, announcing each arrival.
    If the battery runs low, interrupt the patrol (the Nav2 goal is cancelled),
    drive home and wait there until the battery is OK again, then restart the
    route from the first location.

Visualise a running tree with:  py-trees-tree-watcher
"""
import py_trees

from .behaviours import BatteryOk, NavigateToLocation, SetTarget, Speak, WaitForVoiceCommand
from .locations import LocationBook

TREES = ('voice_delivery', 'patrol')


def voice_delivery(book: LocationBook, voice_timeout_s: float = 20.0,
                   nav_timeout_s: float = 180.0) -> py_trees.behaviour.Behaviour:
    mission = py_trees.composites.Sequence(name='Deliver', memory=True, children=[
        WaitForVoiceCommand('Listen for location', book, timeout_s=voice_timeout_s),
        Speak('Confirm', 'Going to the {target_location}.'),
        NavigateToLocation('Drive', book, timeout_s=nav_timeout_s),
        Speak('Arrived', 'I have arrived at the {target_location}.'),
    ])
    attempt = py_trees.composites.Selector(name='Try delivery', memory=True, children=[
        mission,
        Speak('Apologise', 'Sorry, I could not do that. Please try again.'),
    ])
    return py_trees.composites.Sequence(name='Voice Delivery', memory=True, children=[
        Speak('Ask', 'Where should I go? Say ' + ', '.join(book.names()) + '.'),
        attempt,
    ])


def patrol(book: LocationBook, route, min_percent: float = 20.0, min_voltage: float = 11.0,
           nav_timeout_s: float = 180.0, home: str = 'home') -> py_trees.behaviour.Behaviour:
    if not route:
        raise ValueError('patrol_route is empty')
    for name in list(route) + [home]:
        book.get(name)  # fail early on unknown names

    # memory=False here: the battery is re-checked on every tick, so the
    # "go home" steps are abandoned as soon as the battery is OK again.
    go_home = py_trees.composites.Sequence(name='Low battery: go home', memory=False, children=[
        py_trees.decorators.Inverter(name='Battery low?', child=BatteryOk(
            'Battery OK', min_percent=min_percent, min_voltage=min_voltage)),
        py_trees.composites.Sequence(name='Return and charge', memory=True, children=[
            Speak('Announce low battery', 'My battery is low. Returning home.'),
            SetTarget('Target home', home),
            NavigateToLocation('Drive home', book, timeout_s=nav_timeout_s),
            Speak('Announce charging', 'I am home. Waiting for my battery to be charged.'),
            # Stay home until the battery check above starts failing (battery OK)
            py_trees.behaviours.Running(name='Wait for charge'),
        ]),
    ])

    legs = []
    for name in route:
        legs.append(py_trees.composites.Sequence(name=f'Visit {name}', memory=True, children=[
            SetTarget(f'Target {name}', name),
            NavigateToLocation(f'Drive to {name}', book, timeout_s=nav_timeout_s),
            Speak(f'Announce {name}', 'Checking the {target_location}.'),
        ]))
    patrol_route = py_trees.composites.Sequence(name='Patrol route', memory=True, children=legs)

    # memory=False: the battery branch is re-evaluated on every tick and
    # pre-empts (and cancels) a running patrol leg.
    return py_trees.composites.Selector(name='Patrol', memory=False, children=[
        go_home,
        patrol_route,
    ])


def build(tree: str, book: LocationBook, **params) -> py_trees.behaviour.Behaviour:
    if tree == 'voice_delivery':
        return voice_delivery(book, params.get('voice_timeout_s', 20.0),
                              params.get('nav_timeout_s', 180.0))
    if tree == 'patrol':
        return patrol(book, params.get('patrol_route', []),
                      params.get('battery_min_percent', 20.0),
                      params.get('battery_min_voltage', 11.0),
                      params.get('nav_timeout_s', 180.0))
    raise ValueError(f"unknown tree '{tree}', choose one of: {', '.join(TREES)}")
