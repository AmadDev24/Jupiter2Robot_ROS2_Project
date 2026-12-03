#!/usr/bin/env python3
"""Convert a Gazebo Classic world (or model) SDF file to Gazebo Fortress.

What it does:
  * applies the model poses saved in the Classic <state> block (Fortress
    ignores <state>, so without this, models moved in the Classic GUI would
    jump back to where they were first inserted)
  * removes <state>, <gui>, <audio> and Classic-only scene elements
  * removes models that carry Classic ROS plugins (libgazebo_ros_*), e.g. a
    robot that was saved into the world; the robot is spawned at launch instead
  * replaces Classic OGRE material scripts (Gazebo/Grey, Gazebo/Bricks, ...)
    with plain ambient/diffuse/specular colours
  * replaces model://sun and model://ground_plane includes with inline
    versions (those models are not available offline in Fortress)
  * replaces the ODE <physics> block and adds the Fortress world systems
    (physics, user commands, scene broadcaster, sensors, IMU, contact)

Usage:
  classic_to_fortress_world.py INPUT OUTPUT [--world-name NAME] [--keep-model NAME ...]
  classic_to_fortress_world.py --model INPUT OUTPUT    # model.sdf: materials only
"""
import argparse
import sys
import xml.etree.ElementTree as ET

# Approximate colours of the Classic OGRE materials (RGBA).
CLASSIC_COLOURS = {
    'Gazebo/White': '1 1 1 1',
    'Gazebo/WhiteGlow': '1 1 1 1',
    'Gazebo/Black': '0.1 0.1 0.1 1',
    'Gazebo/FlatBlack': '0.1 0.1 0.1 1',
    'Gazebo/BlackTransparent': '0.1 0.1 0.1 0.6',
    'Gazebo/Grey': '0.7 0.7 0.7 1',
    'Gazebo/Gray': '0.7 0.7 0.7 1',
    'Gazebo/DarkGrey': '0.35 0.35 0.35 1',
    'Gazebo/LightGrey': '0.85 0.85 0.85 1',
    'Gazebo/Bricks': '0.62 0.32 0.24 1',
    'Gazebo/Wood': '0.56 0.4 0.24 1',
    'Gazebo/WoodFloor': '0.6 0.45 0.3 1',
    'Gazebo/WoodPallet': '0.65 0.5 0.32 1',
    'Gazebo/Red': '0.8 0.1 0.1 1',
    'Gazebo/Green': '0.1 0.7 0.1 1',
    'Gazebo/Blue': '0.1 0.1 0.8 1',
    'Gazebo/Yellow': '0.9 0.85 0.1 1',
    'Gazebo/Orange': '1 0.5 0.05 1',
    'Gazebo/Purple': '0.5 0.1 0.6 1',
    'Gazebo/Turquoise': '0.1 0.7 0.7 1',
    'Gazebo/Gold': '0.85 0.65 0.15 1',
    'Gazebo/Indigo': '0.3 0.1 0.5 1',
    'Gazebo/Residential': '0.75 0.72 0.65 1',
}
DEFAULT_COLOUR = '0.7 0.7 0.7 1'

WORLD_SYSTEMS = [
    ('ignition-gazebo-physics-system', 'ignition::gazebo::systems::Physics', None),
    ('ignition-gazebo-user-commands-system', 'ignition::gazebo::systems::UserCommands', None),
    ('ignition-gazebo-scene-broadcaster-system', 'ignition::gazebo::systems::SceneBroadcaster', None),
    ('ignition-gazebo-sensors-system', 'ignition::gazebo::systems::Sensors', {'render_engine': 'ogre2'}),
    ('ignition-gazebo-imu-system', 'ignition::gazebo::systems::Imu', None),
    ('ignition-gazebo-contact-system', 'ignition::gazebo::systems::Contact', None),
]

SUN_XML = """
<light type="directional" name="sun">
  <cast_shadows>true</cast_shadows>
  <pose>0 0 10 0 0 0</pose>
  <diffuse>0.8 0.8 0.8 1</diffuse>
  <specular>0.2 0.2 0.2 1</specular>
  <attenuation><range>1000</range><constant>0.9</constant><linear>0.01</linear><quadratic>0.001</quadratic></attenuation>
  <direction>-0.5 0.1 -0.9</direction>
</light>"""

GROUND_XML = """
<model name="ground_plane">
  <static>true</static>
  <link name="link">
    <collision name="collision">
      <geometry><plane><normal>0 0 1</normal><size>100 100</size></plane></geometry>
      <surface><friction><ode><mu>100</mu><mu2>50</mu2></ode></friction></surface>
    </collision>
    <visual name="visual">
      <geometry><plane><normal>0 0 1</normal><size>100 100</size></plane></geometry>
      <material><ambient>0.8 0.8 0.8 1</ambient><diffuse>0.8 0.8 0.8 1</diffuse><specular>0.8 0.8 0.8 1</specular></material>
    </visual>
  </link>
</model>"""


def convert_materials(root):
    count = 0
    for mat in root.iter('material'):
        script = mat.find('script')
        if script is None:
            continue
        name = (script.findtext('name') or '').strip()
        mat.remove(script)
        colour = CLASSIC_COLOURS.get(name, DEFAULT_COLOUR)
        rgb = ' '.join(colour.split()[:3])
        if mat.find('ambient') is None:
            ET.SubElement(mat, 'ambient').text = colour
        if mat.find('diffuse') is None:
            ET.SubElement(mat, 'diffuse').text = colour
        if mat.find('specular') is None:
            ET.SubElement(mat, 'specular').text = '0.1 0.1 0.1 1'
        if name == 'Gazebo/WhiteGlow' and mat.find('emissive') is None:
            ET.SubElement(mat, 'emissive').text = rgb + ' 1'
        count += 1
    return count


def has_classic_ros_plugin(model):
    return any((p.get('filename') or '').startswith('libgazebo_ros')
               for p in model.iter('plugin'))


def convert_world(root, world_name=None, keep=()):
    world = root.find('world')
    if world is None:
        sys.exit('no <world> element found')
    if world_name:
        world.set('name', world_name)
    report = []

    # 1. saved poses from <state>
    state = world.find('state')
    if state is not None:
        saved = {m.get('name'): m.findtext('pose') for m in state.findall('model')}
        for model in world.findall('model'):
            pose = saved.get(model.get('name'))
            if pose:
                el = model.find('pose')
                if el is None:
                    el = ET.Element('pose')
                    model.insert(0, el)
                el.text = pose
        report.append(f'applied saved poses for {len(saved)} models')

    # 2. drop Classic-only elements
    for tag in ('state', 'gui', 'audio', 'physics'):
        for el in world.findall(tag):
            world.remove(el)
    scene = world.find('scene')
    if scene is not None:
        for tag in ('grid', 'origin_visual', 'sky'):
            for el in scene.findall(tag):
                scene.remove(el)

    # 3. remove robots saved into the world
    for model in world.findall('model'):
        if model.get('name') not in keep and has_classic_ros_plugin(model):
            world.remove(model)
            report.append(f"removed saved robot model '{model.get('name')}'")

    # 4. sun / ground plane includes
    for inc in world.findall('include'):
        uri = (inc.findtext('uri') or '').strip()
        if uri == 'model://sun':
            world.remove(inc)
            world.insert(0, ET.fromstring(SUN_XML))
        elif uri == 'model://ground_plane':
            world.remove(inc)
            world.append(ET.fromstring(GROUND_XML))

    # 5. remaining Classic plugins anywhere
    for parent in list(world.iter()):
        for p in parent.findall('plugin'):
            if (p.get('filename') or '').startswith('lib'):
                parent.remove(p)
                report.append(f"removed Classic plugin {p.get('filename')}")

    # 6. Fortress physics + systems at the top of the world
    physics = ET.fromstring(
        '<physics name="1ms" type="ignored">'
        '<max_step_size>0.001</max_step_size>'
        '<real_time_factor>1.0</real_time_factor></physics>')
    world.insert(0, physics)
    for i, (filename, name, params) in enumerate(WORLD_SYSTEMS):
        plugin = ET.Element('plugin', {'filename': filename, 'name': name})
        for key, value in (params or {}).items():
            ET.SubElement(plugin, key).text = value
        world.insert(i, plugin)

    report.append(f'converted {convert_materials(root)} Classic materials')
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('input')
    ap.add_argument('output')
    ap.add_argument('--model', action='store_true', help='input is a model.sdf, convert materials only')
    ap.add_argument('--world-name', help='rename the <world>')
    ap.add_argument('--keep-model', action='append', default=[],
                    help='do not remove this model even if it has Classic ROS plugins')
    args = ap.parse_args()

    tree = ET.parse(args.input)
    root = tree.getroot()
    if root.get('version', '1.0') < '1.8':
        root.set('version', '1.8')
    if args.model:
        report = [f'converted {convert_materials(root)} Classic materials']
    else:
        report = convert_world(root, args.world_name, set(args.keep_model))

    ET.indent(tree, space='  ')
    tree.write(args.output, encoding='unicode', xml_declaration=True)
    with open(args.output, 'a') as f:
        f.write('\n')
    print(f'{args.input} -> {args.output}')
    for line in report:
        print('  ' + line)


if __name__ == '__main__':
    main()
