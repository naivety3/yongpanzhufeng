import re

with open(r'v1\勇攀高峰-v1.0单人练习版.html', 'r', encoding='utf-8') as f:
    content = f.read()

imgs = re.findall(r'src=["\']([^"\']+)["\']', content)
print('Total img src found:', len(imgs))
base64_count = sum(1 for i in imgs if i.startswith('data:'))
file_count = sum(1 for i in imgs if not i.startswith('data:'))
print(f'Base64: {base64_count}, File paths: {file_count}')
if file_count > 0:
    for i in imgs:
        if not i.startswith('data:'):
            print(f'  File: {i}')