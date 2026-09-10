import re

with open(r'v2\勇攀高峰·v2.0手机端多人版.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update NODE_XY - multiply Y coordinates by 2.25
node_xy_match = re.search(r'const NODE_XY = \{([^}]+)\};', content, re.DOTALL)
if node_xy_match:
    node_xy_str = node_xy_match.group(1)
    # Replace Y coordinates (second number in each pair)
    def scale_y(match):
        x = match.group(1)
        y = float(match.group(2))
        return f'{x}, {y * 2.25}'
    new_node_xy = re.sub(r'(\w+):\s*\[\s*([\d.]+),\s*([\d.]+)\s*\]', 
                         lambda m: f'{m.group(1)}: [{m.group(2)}, {float(m.group(3)) * 2.25}]', 
                         node_xy_str)
    content = content[:node_xy_match.start(1)] + new_node_xy + content[node_xy_match.end(1):]
    print('Updated NODE_XY')

# 2. Update SUMMIT_XY - multiply Y by 2.25
summit_match = re.search(r'const SUMMIT_XY = \[([\d.]+),\s*([\d.]+)\];', content)
if summit_match:
    x = summit_match.group(1)
    y = float(summit_match.group(2)) * 2.25
    content = content[:summit_match.start(1)] + x + content[summit_match.end(1):summit_match.start(2)] + str(y) + content[summit_match.end(2):]
    print('Updated SUMMIT_XY')

# 3. Update pct function - change denominator from 791 to 1779.75
content = content.replace('xy[1] / 791 * 100', 'xy[1] / 1779.75 * 100')
print('Updated pct function')

# 4. Update CSS #map-wrap aspect-ratio and width calculation
# aspect-ratio: 1629 / 791 -> 1629 / 1779.75
content = content.replace('aspect-ratio: 1629 / 791', 'aspect-ratio: 1629 / 1779.75')
# width: min(98vw, calc((100vh - 205px) * 2.0594)) -> min(98vw, calc((100vh - 205px) * 0.9153))
content = content.replace('calc((100vh - 205px) * 2.0594)', 'calc((100vh - 205px) * 0.9153)')
print('Updated CSS #map-wrap')

# 5. Update SVG viewBox - "0 0 1629 791" -> "0 0 1629 1779.75"
content = content.replace('viewBox="0 0 1629 791"', 'viewBox="0 0 1629 1779.75"')
print('Updated SVG viewBox')

# 6. Update landscape media query if needed - max-height: 40vh might need to change
# The landscape query is for wide screens, might need different handling
# For now, let's leave it as it targets landscape orientation

# Write back
with open(r'v2\勇攀高峰·v2.0手机端多人版.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done!')