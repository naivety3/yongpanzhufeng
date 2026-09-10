with open(r'v1\勇攀高峰-v1.0单人练习单文件版.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('const DEATH_IMG')
if idx >= 0:
    start_quote = content.find("'", idx)
    end_quote = content.find("'", start_quote + 1)
    b64_part = content[start_quote+1:end_quote]
    if b64_part.startswith('data:image/jpeg;base64,'):
        b64 = b64_part[len('data:image/jpeg;base64,'):]
        import base64
        decoded = base64.b64decode(b64)
        print(f'Single-file: Decoded {len(decoded)} bytes, JPEG: {decoded[:2] == b"\xff\xd8"} ')