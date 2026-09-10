with open(r'v2\勇攀高峰·v2.0手机端多人版.html', 'r', encoding='utf-8') as f:
    content = f.read()

import re

# Find screen-game
for m in re.finditer(r'screen-game', content):
    start = max(0, m.start() - 100)
    end = min(len(content), m.end() + 500)
    print(f"--- screen-game at {m.start()} ---")
    print(content[start:end])
    print()

# Find canvas
for m in re.finditer(r'canvas', content):
    start = max(0, m.start() - 100)
    end = min(len(content), m.end() + 200)
    print(f"--- canvas at {m.start()} ---")
    print(content[start:end])
    print()

# Find map-related CSS
for m in re.finditer(r'\.map|\#map|game-map', content):
    start = max(0, m.start() - 50)
    end = min(len(content), m.end() + 200)
    print(f"--- map at {m.start()} ---")
    print(content[start:end])
    print()