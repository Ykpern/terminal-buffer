"""Replay a terminal transcript incrementally, capture cursor and viewport snapshots, and report the final visible screen."""
from app import Screen

def run(data):
    screen = Screen(data['width'], data['height'])
    frames = []
    for chunk in data['chunks']:
        screen.write(chunk)
        frames.append({'cursor': [screen.x, screen.y], 'screen': screen.render().splitlines()})
    return {'frames': frames, 'screen': screen.render().splitlines(), 'cursor': [screen.x, screen.y]}
