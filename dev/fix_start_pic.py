with open(r'v2\勇攀高峰·v2.0手机端多人版.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix start-pic width calculation - it should use its own aspect ratio 4668/2000 = 2.334
old = '.start-pic { width: min(98vw, calc((100vh - 205px) * 0.9153)); aspect-ratio: 4668 / 2000;'
new = '.start-pic { width: min(98vw, calc((100vh - 205px) * 2.334)); aspect-ratio: 4668 / 2000;'

if old in content:
    content = content.replace(old, new)
    with open(r'v2\勇攀高峰·v2.0手机端多人版.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Fixed start-pic')
else:
    print('Pattern not found, checking...')
    # Find the actual pattern
    import re
    for m in re.finditer(r'\.start-pic\s*\{[^}]+\}', content):
        print(m.group(0)[:200])