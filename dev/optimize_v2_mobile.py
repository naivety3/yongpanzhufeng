# -*- coding: utf-8 -*-
"""
v2 移动端优化脚本
功能：
1. 响应式布局（CSS Grid/Flex + 媒体查询）
2. 视觉升级（毛玻璃、渐变、阴影、圆角）
3. 动画系统（CSS过渡 + Canvas天气粒子）
4. 移动端交互（大按钮、底部固定操作栏、滑动手势）
5. 横竖屏适配
"""

import re

SRC = r"F:\勇攀珠峰\v2\勇攀高峰-v2.0多人热座版.html"
DST = r"F:\勇攀珠峰\v2\勇攀高峰-v2.0多人热座版.html"

with open(SRC, 'r', encoding='utf-8') as f:
    html = f.read()

print(f"原文件大小: {len(html)} 字符")

# ============ 1. 替换 CSS 部分 ============
old_css = re.search(r'<style>.*?</style>', html, re.DOTALL).group(0)

new_css = '''<style>
/* ===== 基础与变量 ===== */
:root {
  --bg: #0b1120;
  --panel: rgba(16, 24, 48, 0.85);
  --accent: #4ecdc4;
  --accent2: #ff6b6b;
  --gold: #ffd93d;
  --text: #e0e6ed;
  --muted: #8892a0;
  --glass: rgba(255,255,255,0.06);
  --glass-border: rgba(255,255,255,0.1);
  --shadow: 0 8px 32px rgba(0,0,0,0.4);
  --radius: 16px;
  --radius-sm: 10px;
  --transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}

* { margin: 0; padding: 0; box-sizing: border-box; -webkit-tap-highlight-color: transparent; }

html, body {
  width: 100%; height: 100%;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  overflow: hidden;
  touch-action: manipulation;
}

/* ===== 粒子画布 ===== */
#particle-canvas {
  position: fixed; top: 0; left: 0;
  width: 100%; height: 100%;
  pointer-events: none;
  z-index: 0;
}

/* ===== 页面容器 ===== */
.page {
  display: none;
  width: 100%; height: 100%;
  position: relative;
  z-index: 1;
  flex-direction: column;
  overflow: hidden;
}
.page.active { display: flex; }

/* ===== 开始页面 ===== */
#start-page {
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0b1120 0%, #1a2744 50%, #0b1120 100%);
}

.start-bg {
  position: absolute;
  inset: 0;
  opacity: 0.15;
  background-size: cover;
  background-position: center;
  filter: blur(2px);
  animation: bgPulse 8s ease-in-out infinite;
}

@keyframes bgPulse {
  0%, 100% { transform: scale(1); opacity: 0.15; }
  50% { transform: scale(1.05); opacity: 0.2; }
}

.start-content {
  position: relative;
  z-index: 2;
  text-align: center;
  padding: 20px;
  max-width: 600px;
  width: 90%;
  animation: fadeInUp 0.8s ease-out;
}

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(40px); }
  to { opacity: 1; transform: translateY(0); }
}

.start-content h1 {
  font-size: clamp(2rem, 8vw, 3.5rem);
  font-weight: 800;
  background: linear-gradient(135deg, var(--accent), var(--gold));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 12px;
  letter-spacing: 4px;
  text-shadow: none;
}

.start-content .subtitle {
  font-size: clamp(0.9rem, 3vw, 1.1rem);
  color: var(--muted);
  margin-bottom: 40px;
  line-height: 1.6;
}

.start-content .version-tag {
  display: inline-block;
  padding: 6px 16px;
  background: var(--glass);
  border: 1px solid var(--glass-border);
  border-radius: 20px;
  font-size: 0.85rem;
  color: var(--accent);
  margin-bottom: 30px;
  backdrop-filter: blur(10px);
}

/* ===== 玻璃面板 ===== */
.glass-panel {
  background: var(--panel);
  backdrop-filter: blur(20px) saturate(1.2);
  -webkit-backdrop-filter: blur(20px) saturate(1.2);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  transition: var(--transition);
}

.glass-panel:hover {
  border-color: rgba(78, 205, 196, 0.3);
  box-shadow: 0 12px 40px rgba(0,0,0,0.5), 0 0 20px rgba(78, 205, 196, 0.1);
}

/* ===== 按钮系统 ===== */
.pbtn {
  padding: 14px 28px;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  color: #fff;
  background: linear-gradient(135deg, #3a5a8a, #2a4a6a);
  box-shadow: 0 4px 15px rgba(0,0,0,0.3);
  transition: var(--transition);
  position: relative;
  overflow: hidden;
  min-height: 48px;
  min-width: 120px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.pbtn::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(255,255,255,0.1), transparent);
  opacity: 0;
  transition: opacity 0.3s;
}

.pbtn:hover::before, .pbtn:active::before { opacity: 1; }

.pbtn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0,0,0,0.4);
}

.pbtn:active {
  transform: translateY(0) scale(0.98);
}

.pbtn.primary {
  background: linear-gradient(135deg, var(--accent), #3db8b0);
  box-shadow: 0 4px 20px rgba(78, 205, 196, 0.3);
}

.pbtn.primary:hover {
  box-shadow: 0 6px 25px rgba(78, 205, 196, 0.4);
}

.pbtn.danger {
  background: linear-gradient(135deg, var(--accent2), #e55a5a);
  box-shadow: 0 4px 20px rgba(255, 107, 107, 0.3);
}

.pbtn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
  transform: none !important;
}

/* ===== 输入框 ===== */
input[type="text"], input[type="number"], select {
  padding: 12px 16px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--glass-border);
  background: var(--glass);
  color: var(--text);
  font-size: 1rem;
  outline: none;
  transition: var(--transition);
  width: 100%;
  min-height: 48px;
}

input:focus, select:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(78, 205, 196, 0.15);
  background: rgba(255,255,255,0.08);
}

/* ===== 游戏主页面布局 ===== */
#game-page {
  padding: 12px;
  gap: 10px;
}

/* 顶部信息栏 */
.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 16px;
  gap: 10px;
  flex-shrink: 0;
}

.top-bar .day-info {
  font-size: clamp(0.85rem, 2.5vw, 1rem);
  color: var(--muted);
  display: flex;
  align-items: center;
  gap: 8px;
}

.top-bar .day-info .weather-icon {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  object-fit: cover;
  box-shadow: 0 2px 8px rgba(0,0,0,0.3);
}

/* 队伍顺序条 */
.team-bar {
  display: flex;
  gap: 8px;
  padding: 8px;
  overflow-x: auto;
  scrollbar-width: none;
  -ms-overflow-style: none;
  flex-shrink: 0;
}

.team-bar::-webkit-scrollbar { display: none; }

.team-chip {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-radius: 24px;
  background: var(--glass);
  border: 2px solid transparent;
  white-space: nowrap;
  transition: var(--transition);
  font-size: 0.85rem;
  cursor: pointer;
}

.team-chip.active {
  border-color: var(--accent);
  background: rgba(78, 205, 196, 0.15);
  box-shadow: 0 0 12px rgba(78, 205, 196, 0.2);
  transform: scale(1.05);
}

.team-chip .flag {
  width: 18px;
  height: 18px;
  border-radius: 4px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.3);
  animation: flagWave 2s ease-in-out infinite;
  transform-origin: left center;
}

@keyframes flagWave {
  0%, 100% { transform: rotate(0deg) skewX(0deg); }
  25% { transform: rotate(3deg) skewX(-2deg); }
  75% { transform: rotate(-2deg) skewX(1deg); }
}

/* 主内容区 */
.main-content {
  display: grid;
  grid-template-columns: 1fr 280px;
  gap: 12px;
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

/* 地图区 */
.map-container {
  position: relative;
  border-radius: var(--radius);
  overflow: hidden;
  background: linear-gradient(180deg, #1a2744 0%, #0d1a2d 100%);
  box-shadow: inset 0 0 40px rgba(0,0,0,0.3);
}

.map-container::before {
  content: '';
  position: absolute;
  inset: 0;
  background: url('data:image/svg+xml,<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 100 100\"><circle cx=\"50\" cy=\"50\" r=\"1\" fill=\"rgba(255,255,255,0.03)\"/></svg>');
  background-size: 30px 30px;
  pointer-events: none;
}

.map-img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  opacity: 0.9;
  transition: opacity 0.5s;
}

/* 地图标记点 */
.map-marker {
  position: absolute;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.75rem;
  font-weight: 700;
  color: #fff;
  box-shadow: 0 2px 10px rgba(0,0,0,0.4);
  transition: var(--transition);
  animation: markerPulse 2s ease-in-out infinite;
  border: 2px solid rgba(255,255,255,0.3);
}

@keyframes markerPulse {
  0%, 100% { box-shadow: 0 2px 10px rgba(0,0,0,0.4), 0 0 0 0 rgba(255,255,255,0.2); }
  50% { box-shadow: 0 2px 10px rgba(0,0,0,0.4), 0 0 0 8px rgba(255,255,255,0); }
}

.map-marker.current {
  transform: scale(1.3);
  z-index: 10;
  border-color: var(--gold);
  animation: markerPulse 1s ease-in-out infinite;
}

/* 侧边信息面板 */
.info-panel {
  display: flex;
  flex-direction: column;
  gap: 10px;
  overflow-y: auto;
  padding-right: 4px;
}

.info-panel::-webkit-scrollbar { width: 4px; }
.info-panel::-webkit-scrollbar-thumb { background: var(--glass-border); border-radius: 4px; }

.info-card {
  padding: 14px;
  border-radius: var(--radius-sm);
  background: var(--glass);
  border: 1px solid var(--glass-border);
  transition: var(--transition);
}

.info-card:hover {
  background: rgba(255,255,255,0.08);
  transform: translateX(4px);
}

.info-card .label {
  font-size: 0.75rem;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 4px;
}

.info-card .value {
  font-size: clamp(1.1rem, 3vw, 1.4rem);
  font-weight: 700;
  color: var(--text);
}

.info-card .value.accent { color: var(--accent); }
.info-card .value.gold { color: var(--gold); }
.info-card .value.danger { color: var(--accent2); }

/* 健康条 */
.health-bar {
  height: 8px;
  border-radius: 4px;
  background: rgba(255,255,255,0.1);
  overflow: hidden;
  margin-top: 6px;
}

.health-bar .fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.5s ease, background 0.5s ease;
  background: linear-gradient(90deg, var(--accent2), var(--gold));
}

/* 底部操作栏 */
.action-bar {
  display: flex;
  gap: 10px;
  padding: 12px;
  justify-content: center;
  flex-wrap: wrap;
  flex-shrink: 0;
}

.action-bar .pbtn {
  min-width: 100px;
  padding: 12px 20px;
  font-size: 0.95rem;
}

/* ===== 弹窗/覆盖层 ===== */
#overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.7);
  backdrop-filter: blur(8px);
  display: none;
  align-items: center;
  justify-content: center;
  z-index: 100;
  padding: 20px;
  opacity: 0;
  transition: opacity 0.3s;
}

#overlay.show {
  display: flex;
  opacity: 1;
}

.overlay-panel {
  background: var(--panel);
  backdrop-filter: blur(30px);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius);
  padding: 24px;
  max-width: 90vw;
  max-height: 85vh;
  overflow-y: auto;
  width: 100%;
  box-shadow: var(--shadow);
  animation: panelIn 0.3s ease-out;
}

@keyframes panelIn {
  from { opacity: 0; transform: scale(0.9) translateY(20px); }
  to { opacity: 1; transform: scale(1) translateY(0); }
}

.overlay-panel h2 {
  font-size: 1.3rem;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 商店网格 */
.shop-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 12px;
  margin: 16px 0;
}

.shop-item {
  padding: 14px;
  border-radius: var(--radius-sm);
  background: var(--glass);
  border: 1px solid var(--glass-border);
  text-align: center;
  transition: var(--transition);
  cursor: pointer;
  position: relative;
  overflow: hidden;
}

.shop-item::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(78,205,196,0.1), transparent);
  opacity: 0;
  transition: opacity 0.3s;
}

.shop-item:hover::before, .shop-item:active::before { opacity: 1; }

.shop-item:hover, .shop-item:active {
  transform: translateY(-4px);
  border-color: rgba(78, 205, 196, 0.3);
  box-shadow: 0 8px 24px rgba(0,0,0,0.3);
}

.shop-item img {
  width: 48px;
  height: 48px;
  object-fit: contain;
  margin-bottom: 8px;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.3));
  transition: transform 0.3s;
}

.shop-item:hover img, .shop-item:active img { transform: scale(1.1); }

.shop-item .name { font-size: 0.85rem; font-weight: 600; margin-bottom: 4px; }
.shop-item .price { font-size: 0.8rem; color: var(--gold); }

/* ===== 结算页面 ===== */
#result-page {
  align-items: center;
  justify-content: center;
  padding: 20px;
  background: linear-gradient(135deg, #0b1120, #1a2744);
}

.result-card {
  width: 100%;
  max-width: 500px;
  text-align: center;
  padding: 32px 24px;
}

.result-card h2 {
  font-size: 1.8rem;
  margin-bottom: 8px;
  background: linear-gradient(135deg, var(--gold), #ff9f43);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.rank-list {
  margin: 20px 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.rank-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px;
  border-radius: var(--radius-sm);
  background: var(--glass);
  border: 1px solid var(--glass-border);
  transition: var(--transition);
  animation: slideIn 0.4s ease-out backwards;
}

@keyframes slideIn {
  from { opacity: 0; transform: translateX(-30px); }
  to { opacity: 1; transform: translateX(0); }
}

.rank-item:nth-child(1) { animation-delay: 0.1s; border-color: rgba(255, 217, 61, 0.3); background: rgba(255, 217, 61, 0.05); }
.rank-item:nth-child(2) { animation-delay: 0.2s; }
.rank-item:nth-child(3) { animation-delay: 0.3s; }

.rank-item .rank-num {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 0.9rem;
  background: var(--glass);
  border: 2px solid var(--glass-border);
}

.rank-item:nth-child(1) .rank-num { background: rgba(255, 217, 61, 0.2); border-color: var(--gold); color: var(--gold); }

.rank-item .team-name { flex: 1; text-align: left; font-weight: 600; }
.rank-item .score { font-size: 1.1rem; font-weight: 700; color: var(--accent); }

/* ===== 历史榜 ===== */
.history-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin: 16px 0;
}

.history-item {
  padding: 12px 16px;
  border-radius: var(--radius-sm);
  background: var(--glass);
  border: 1px solid var(--glass-border);
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.9rem;
  transition: var(--transition);
}

.history-item:hover {
  background: rgba(255,255,255,0.08);
  transform: translateX(4px);
}

/* ===== 横屏提示 ===== */
#orientation-hint {
  position: fixed;
  inset: 0;
  background: var(--bg);
  z-index: 9999;
  display: none;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  gap: 20px;
  text-align: center;
  padding: 20px;
}

#orientation-hint .phone-icon {
  width: 60px;
  height: 100px;
  border: 3px solid var(--accent);
  border-radius: 8px;
  animation: rotatePhone 2s ease-in-out infinite;
  position: relative;
}

#orientation-hint .phone-icon::after {
  content: '';
  position: absolute;
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  width: 40px; height: 3px;
  background: var(--accent);
}

@keyframes rotatePhone {
  0%, 100% { transform: rotate(0deg); }
  50% { transform: rotate(90deg); }
}

/* ===== 响应式：手机端 ===== */
@media (max-width: 768px) {
  :root { --radius: 12px; --radius-sm: 8px; }
  
  .main-content {
    grid-template-columns: 1fr;
    grid-template-rows: 1fr auto;
  }
  
  .info-panel {
    flex-direction: row;
    flex-wrap: wrap;
    gap: 8px;
  }
  
  .info-card {
    flex: 1;
    min-width: 100px;
    padding: 10px;
  }
  
  .info-card .value { font-size: 1rem; }
  
  .action-bar {
    padding: 8px;
    gap: 6px;
  }
  
  .action-bar .pbtn {
    min-width: 80px;
    padding: 10px 14px;
    font-size: 0.85rem;
    min-height: 44px;
  }
  
  .shop-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
  }
  
  .overlay-panel {
    padding: 16px;
    max-height: 90vh;
  }
  
  .team-chip { padding: 6px 10px; font-size: 0.8rem; }
  .team-chip .flag { width: 14px; height: 14px; }
}

/* 小屏手机 */
@media (max-width: 380px) {
  .action-bar .pbtn { min-width: 70px; padding: 8px 10px; font-size: 0.8rem; }
  .shop-grid { grid-template-columns: repeat(2, 1fr); }
  .info-card { min-width: 80px; }
}

/* 横屏检测 */
@media (orientation: portrait) and (max-width: 768px) {
  #orientation-hint { display: flex; }
  .page.active { display: none !important; }
}

/* ===== 工具类 ===== */
.row-btns {
  display: flex;
  gap: 10px;
  justify-content: center;
  margin-top: 16px;
  flex-wrap: wrap;
}

.text-center { text-align: center; }
.mb-1 { margin-bottom: 8px; }
.mb-2 { margin-bottom: 16px; }
.mt-1 { margin-top: 8px; }
.mt-2 { margin-top: 16px; }

/* 滚动条美化 */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--glass-border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.2); }
</style>'''

html = html.replace(old_css, new_css)
print("CSS 替换完成")

# ============ 2. 添加粒子画布 ============
# 在 <body> 后添加 canvas
html = html.replace('<body>', '<body>\n<canvas id="particle-canvas"></canvas>\n<div id="orientation-hint">\n  <div class="phone-icon"></div>\n  <p>请旋转手机至横屏</p>\n  <p style="color:var(--muted);font-size:0.85rem;">获得最佳游戏体验</p>\n</div>')

print("粒子画布和横屏提示添加完成")

# ============ 3. 添加粒子动画 JS ============
particle_js = '''
/* ===== 天气粒子系统 ===== */
const ParticleSystem = {
  canvas: null,
  ctx: null,
  particles: [],
  type: 'none',
  
  init() {
    this.canvas = document.getElementById('particle-canvas');
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext('2d');
    this.resize();
    window.addEventListener('resize', () => this.resize());
    this.animate();
  },
  
  resize() {
    if (!this.canvas) return;
    this.canvas.width = window.innerWidth;
    this.canvas.height = window.innerHeight;
  },
  
  setWeather(type) {
    this.type = type;
    this.particles = [];
    const count = type === '暴风雪' ? 150 : type === '降雪' ? 80 : 0;
    for (let i = 0; i < count; i++) {
      this.particles.push(this.createParticle());
    }
  },
  
  createParticle() {
    const w = this.canvas.width;
    const h = this.canvas.height;
    return {
      x: Math.random() * w,
      y: Math.random() * h,
      size: Math.random() * 3 + 1,
      speedX: (Math.random() - 0.5) * (this.type === '暴风雪' ? 4 : 1),
      speedY: Math.random() * 2 + 1,
      opacity: Math.random() * 0.6 + 0.2,
      swing: Math.random() * 2,
      swingSpeed: Math.random() * 0.02 + 0.01
    };
  },
  
  animate() {
    if (!this.ctx) return;
    const ctx = this.ctx;
    const w = this.canvas.width;
    const h = this.canvas.height;
    
    ctx.clearRect(0, 0, w, h);
    
    if (this.type === 'none' || this.particles.length === 0) {
      requestAnimationFrame(() => this.animate());
      return;
    }
    
    ctx.fillStyle = this.type === '暴风雪' ? 'rgba(255,255,255,0.8)' : 'rgba(255,255,255,0.6)';
    
    this.particles.forEach(p => {
      p.y += p.speedY;
      p.x += p.speedX + Math.sin(p.swing) * 0.5;
      p.swing += p.swingSpeed;
      
      if (p.y > h) {
        p.y = -10;
        p.x = Math.random() * w;
      }
      if (p.x > w) p.x = 0;
      if (p.x < 0) p.x = w;
      
      ctx.globalAlpha = p.opacity;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.fill();
    });
    
    ctx.globalAlpha = 1;
    requestAnimationFrame(() => this.animate());
  }
};

// 初始化粒子系统
document.addEventListener('DOMContentLoaded', () => {
  ParticleSystem.init();
});

'''

# 找到第一个 <script> 标签，在其后插入粒子系统
first_script = html.find('<script>')
if first_script > 0:
    html = html[:first_script+8] + '\n' + particle_js + html[first_script+8:]
    print("粒子系统 JS 添加完成")

# ============ 4. 保存文件 ============
with open(DST, 'w', encoding='utf-8') as f:
    f.write(html)

print(f"优化完成！新文件大小: {len(html)} 字符")
print(f"保存至: {DST}")
