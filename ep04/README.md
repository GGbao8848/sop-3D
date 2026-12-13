# EP04《让红灯说话》Three.js 场景

SOP 合规检测第四集的数字孪生场景：双机位、四颗螺柱、工具红灯、P01–P04 顺序判定与 `SOP PASS` 落版。

![preview](docs/preview.jpg)

## 规格

| 项 | 值 |
|---|---|
| 画幅 | 1440×1080（4:3） |
| 时长 | 136.4 秒 |
| 帧率 | 30 fps |
| 渲染 | Playwright + Chrome，逐帧截图后 ffmpeg 编码 |
| 依赖 | three 0.187、playwright-core 1.56 |

## 场景内容

- 工作台、夹具、模拟产品件（2.20×0.55），四颗螺柱；
- **CAM 01**：上方俯拍，看整体操作顺序；
- **CAM 02**：工作台左侧、约 1.85 米高、离台约 2 米，侧拍工具与红灯；
- 工具面板下半段红色指示灯；红灯亮 = 该颗到位；
- SOP 面板 P01–P04 逐行 `✓ 通过`，四颗完成弹出 `✓ SOP PASS 04/04`；
- 含 CAM 02 从左前方移到左侧并抬高的过程。

## 时间轴（约）

| 时间 | 内容 |
|---|---|
| 0–12s | 全景开场，双机位与工作台 |
| 12–26s | CAM 01 俯拍，红灯盲区 |
| 26–41s | CAM 02 移位、抬高 |
| 41–65s | 侧视机位、红灯可见、双机分工 |
| 65–80s | 数据集面板（241 帧 / 单类 TOOL / YOLOX-Tiny） |
| 80–96s | 红灯检测、黄色旋钮误识别与排除 |
| 96–110s | 四颗螺柱逐颗 PASS，PASS 徽标 |
| 110–136.4s | 数字孪生说明、下一步、落版 |

## 文件

| 文件 | 作用 |
|---|---|
| `index.html` | 舞台、HUD、字幕层、样式 |
| `scene.js` | 三维场景：工作台、产品件、四颗螺柱、CAM 01/02、工具、工人、灯光 |
| `main.js` | 136.4 秒时间轴：镜头、工具/工人动画、HUD、SOP 判定 |
| `server.mjs` | 本地静态服务器 |
| `render.mjs` | 逐帧/静帧渲染（Playwright） |
| `render_range.mjs` | 指定时间段重渲染（用于局部改时间轴） |
| `package.json` | 依赖与 `npm run serve` |

## 运行

```bash
npm install
node server.mjs
# 浏览器打开 http://127.0.0.1:4173/?play
```

`?t=56` 可直接看某一秒的静帧。

## 渲染

```bash
# 静帧
node render.mjs stills 0 36 56 106

# 全片（30fps，0–136.4s）
FPS=30 START=0 END=136.4 node render.mjs video
```

- `CHROME` 环境变量可指定 Chrome 路径；默认 `C:/Program Files/Google/Chrome/Application/chrome.exe`。
- `OUT` 环境变量可指定帧输出目录；默认 `frames/`。
- 编码示例：

```bash
ffmpeg -framerate 30 -i frames/f%05d.jpg -c:v libx264 -pix_fmt yuv420p -crf 18 out/ep04.mp4
```

## 局部重渲染

`render_range.mjs` 按全局帧号写入 `frames/`，适合只改某一段：

```bash
node render_range.mjs 96 114.2
```

## 说明

- 场景为程序化建模，不含实拍照片；
- 工具、工人、产品件均为简化示意，不代表真实设备尺寸；
- 成片中的口播、字幕和音乐不在本仓库；
- 依赖许可证：three（MIT）、playwright-core（Apache-2.0）。
