with open(r'v1\勇攀高峰-v1.0单人练习版.html', 'r', encoding='utf-8') as f:
    content = f.read()

idx = content.find('const DEATH_IMG')
if idx >= 0:
    start_quote = content.find("'", idx)
    end_quote = content.find("'", start_quote + 1)
    print(f'start_quote: {start_quote}, end_quote: {end_quote}')
    if end_quote > start_quote:
        full = content[idx:end_quote+2]
        print(f'Full length: {len(full)}')
        b64_part = content[start_quote+1:end_quote]
        print(f'Base64 part length: {len(b64_part)}')
        if b64_part.startswith('data:image/jpeg;base64,'):
            b64 = b64_part[len('data:image/jpeg;base64,'):]
            print(f'Pure base64 length: {len(b64)}')
            import base64
            try:
                decoded = base64.b64decode(b64)
                print(f'Decoded: {len(decoded)} bytes')
                if decoded[:2] == b'\xff\xd8':
                    print('JPEG header: OK')
                else:
                    print(f'JPEG header: {decoded[:4]}')
            except Exception as e:
                print(f'Decode error: {e}')