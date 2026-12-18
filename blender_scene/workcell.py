"""Fictional EP08 workcell. Metres, Z up. No Blender dependency for planning."""
FIXTURE_XY = [(-.95,-.188),(-.77,.231),(-.62,-.243),(-.415,.222),(-.244,-.225),(-.12,.242),(.175,-.249),(.303,.220),(.586,-.211),(.733,.227),(.956,-.159)]
TARGETS = {f'P{i:02}': (x, y - .38, .971)
           for i, (x, y) in enumerate(FIXTURE_XY, 1)}
BASE_POINT = 'P05'
OPERATOR_POINT = 'P09'
FPS = 60
SOCKET_Z = .972
# frame, vertical clearance, switch travel, lamp
CYCLE = (
    (1, .048, 0, 0), (19, .033, 0, 0), (45, 0, 0, 0),
    (51, 0, 0, 0), (63, 0, .007, 1), (78, 0, .007, 1),
    (85, 0, 0, 1), (95, 0, 0, 0), (112, .051, 0, 0),
    (121, .051, 0, 0),
)


def confirmed(point, xyz, lamp):
    x, y, _ = TARGETS[point]
    return (lamp >= .95 and abs(xyz[2] - SOCKET_Z) <= .002
            and (xyz[0] - x)**2 + (xyz[1] - y)**2 <= .005**2)


def bind_display(data, point, frame):
    """Rebind both console and locator rings on switching shots. Latch until clip end."""
    if point not in TARGETS or frame <= 1:
        raise ValueError((point, frame))
    for name in TARGETS:
        material = data.materials['Indicator ' + name]
        material.node_tree.animation_data_clear()
        inputs = material.node_tree.nodes.get('Principled BSDF').inputs
        for channel in ('Base Color', 'Emission Color'):
            socket = inputs[channel]
            socket.default_value = (.034, .09, .12, 1)
            if name == point:
                socket.keyframe_insert(data_path='default_value', frame=frame-1)
                socket.default_value = (.035, .92, .48, 1)
                socket.keyframe_insert(data_path='default_value', frame=frame)
