# -*- coding: utf-8 -*-
"""构建 v2.0 单文件版：把目录下所有 19 张图片全部内嵌为 base64（天气/大图降采样到 256px）"""
import base64, io, os, re
from PIL import Image

SRC = r"F:\勇攀珠峰\v2\勇攀高峰-v2.0多人热座版.html"
DST = r"F:\勇攀珠峰\v2\勇攀高峰-v2.0多人热座单文件版.html"
os.chdir(r"F:\勇攀珠峰\v2")

html = open(SRC, encoding="utf-8").read()

# 这 19 张图片全部内嵌（v1 单文件版的做法）
ALL_IMAGES = [
    '开始页面.jpeg', '游戏主要页面.png', '晴天.png', '降雪.jpeg', '暴风雪.jpeg',
    '高山数码相机.png', '海拔扫描仪.png', '气象卫星系统.png', '神山护身符.png',
    '头盔摄像机.png', '望远镜.png', '营地帐篷.png', '1氧气单位（大本营）.png',
    '1氧气单位（任何营地）.png', '薄荷茶包.png', '登山杖.png', '信号枪.png',
    '应急系统.png', '急救包.png'
]

# 天气图降采样到 256px
DOWNSCALE = {r: 256 for r in ['晴天.png', '降雪.jpeg', '暴风雪.jpeg']}

def to_data_url(fname):
    mime = 'image/jpeg' if fname.lower().endswith(('.jpeg', '.jpg')) else 'image/png'
    if fname in DOWNSCALE:
        im = Image.open(fname).convert('RGB')
        im = im.resize((DOWNSCALE[fname], DOWNSCALE[fname]), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=88)
        data = buf.getvalue()
    else:
        data = open(fname, 'rb').read()
    return f'data:{mime};base64,' + base64.b64encode(data).decode()

count = 0
for fname in ALL_IMAGES:
    if not os.path.exists(fname):
        print(f'! 缺失（跳过内嵌）: {fname}')
        continue
    url = to_data_url(fname)
    n = html.count(fname)
    html = html.replace(fname, url)
    count += n
    print(f'{fname}: 替换 {n} 处 -> {len(url)//1024}KB')

open(DST, 'w', encoding='utf-8').write(html)
size = os.path.getsize(DST) / 1024 / 1024
print(f'\n构建完成: {DST}  ({size:.1f}MB, 共替换 {count} 处引用)')

# 校验
leftover = [f for f in ALL_IMAGES if f in html]
print('残留引用检查:', '通过，无残留' if not leftover else f'失败 {leftover}')