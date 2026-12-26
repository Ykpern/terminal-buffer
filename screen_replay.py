"""Replay a terminal transcript incrementally, capture cursor and viewport snapshots, and report the final visible screen."""
from terminal_screen import Screen

def base_run(data):
    screen = Screen(data['width'], data['height'])
    frames = []
    for chunk in data['chunks']:
        screen.write(chunk)
        frames.append({'cursor': [screen.x, screen.y], 'screen': screen.render().splitlines()})
    return {'frames': frames, 'screen': screen.render().splitlines(), 'cursor': [screen.x, screen.y]}


from scrollback_engine import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
