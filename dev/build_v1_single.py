import re, pathlib, base64

root = pathlib.Path('F:/勇攀珠峰')
src = (root / 'v1/勇攀高峰-v1.0单人练习版.html').read_text(encoding='utf-8')
pat = re.compile(r'<img\s+src="([^"]+)">')
imgs = {}
n = 0

def repl(m):
    global n
    p = root / 'v1' / m.group(1)
    if p.exists():
        b64 = base64.b64encode(p.read_bytes()).decode()
        ext = p.suffix.lower().strip('.')
        mime_map = {'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'gif': 'image/gif', 'webp': 'image/webp'}
        mime = mime_map.get(ext, 'image/png')
        imgs[m.group(1)] = f'data:{mime};base64,{b64}'
        n += 1
    return m.group(0)

src = pat.sub(repl, src)
for url, data in imgs.items():
    src = src.replace(f'src="{url}"', f'src="{data}"')

out = root / 'v1/勇攀高峰-v1.0单人练习单文件版.html'
out.write_text(src, encoding='utf-8')
residual = len([1 for m in pat.finditer(src) if not m.group(1).startswith('data:')])
print(f'v1 单文件版构建完成（替换 {n} 张图片，残留 {residual}）')
