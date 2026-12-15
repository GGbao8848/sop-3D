# EP06 · 《我带 GPT-6.3 进车间》

**EP07 从 [本人原声版工程](voice_cut/) 继续**，使用相同的 scene/、实际 41 段剪辑、6 轮重构对话、音乐/特效、原台词及 63 条同步字幕。验收成片的指纹在 voice_cut/locks.json，影片归档在本人私有工程；两张实交封面在 voice_cut/covers/。原录音和独立干声不上公开库。

## 历史基线 · 无口播版

下面是 **竖直螺柱修正版，1080×1080、60fps、144 秒无口播工程**。22 个编辑段、四轮模拟 AI 对话、原创音乐和音效。整片保持 60fps；移动的手、工具和电影合成中的文字/滚动，按实际输出时刻生成；证据停帧和为口播留的静止画面是有意停住，不是缺帧。没有把 30 帧画面插成 60。

## 继承的三维基线

请克隆带**这版已验证交接**的 EP06 源码提交，使用 **本目录 `scene/index.html` 及它的完整 `scene/`**；不要以较老的 EP04 目录或一路漂移的分支名称作为默认起点。上集成片用于镜头和造型验收。验收基准自带 layout.js 的四个旧示范点；EP06 的实际 20 点定义在 scene/ep06-sheet.js，经 scene/fixture.js 接入当前工程。不要直接拿旧示范点当 EP06 数据。此目录的 `approved-reference.json` 是原始验收谱系；`EP06-场景资产清单.json` 是本次确认版本。实际 60 帧绘制/剪辑入口分别是 `capture60.py`、`compose60.py`，节奏和镜头见 `timeline.csv`，附件/对话见 `dialogue.json`。

- **基准**：EP04 固定 `01bd27de2e354c831372b2bf50ca24a713f19166` 的验收模型和镜头，EP05 实际发布画面用来做一致性对照。头颈、防护装具、工服、手套、原有布光、相机机架、远端屏幕、工具和自然动作保留原版本；`scene/main.js` 保留原世界求解器、套筒姿态和原机位，扩展独立渲染接口。EP06 螺柱按板面法线锁轴，不再继承套筒倾角。
- **本集同意的改动**：`scene/ep06-sheet.js` 和 `scene/fixture.js` 使用源于虚构设计的 11 银＋9 哑黑点位，螺柱比前稿细 12% / 矮 10%，底座小幅收紧，关掉仅用于演示的台面环、光晕、顶部亮点，工具红灯保留。颜色仅用于故事辨识，不代表真实工件或算法阈值。
- **合成**：`capture-plan.json` 逐镜列出源时间、机位、独立渲染的帧数。镜头沿用原始 1440×1080 的投影，只将中间 1080×1080 像素裁出，未把低画质底片放大。暂停的侧面窗口标注为「亮灯瞬间」。
- **无口播工程公开安全**：不含实际工位资料、真实身份或模型权重、原声和 MP4 成片。合成的所有聊天、点位和延迟是为了讲清方法；不代表产线实测精度、现场延迟秒数或原因。第三方公开模型网格引用及许可在 `scene/NOTICE.md`，不用再下载头部原始 OBJ。Noto Sans CJK 使用 OFL 1.1，本仓库不内嵌字体。

## 螺柱修正记录

旧掰检演示把当前螺柱根部旋转设成工具角度。查动画在本片实际 497 个源时刻上的取值，279 帧里至少一颗螺柱受影响，最高 20.63°（这只是旧模拟画面的几何偏差，非现场测量）。本版在原场景保持 20 颗轴线永远沿板面法线。旋转的工具仍使用原握姿和原动作。既有生成盘只重渲了这 279 个时刻，其他帧的工件本来无倾斜，继续复用。没有通过转相机或调整背景遮掩。

本次验收逐帧检查 `axisErrorDegrees`，并对比新旧画面的机位、螺柱根部投影、套筒和红灯投影一致。仅用于核对的对照图上有导向虚线，成片无此虚线。 `affected.json` 为复现修正用可审阅清单，`axis-audit.mjs` 为定位旧轴线的计算脚本。全新重建会把所有原生帧使用修正模型重新渲染，不需要旧视频。

## 独立复现

Python 3.12、FFmpeg 7（libx264、AAC）、Node.js 24 和 Chrome/Chromium。先装 Noto Sans CJK SC，对应 TTC 默认路径 `/usr/share/fonts/opentype/noto`（可用 `NOTO_DIR` 改）。无 Docker 或 WSL 依赖；Windows 上可逐个执行 Python 命令，不用 Bash 脚本。

    python -m pip install -r requirements.txt
    npm ci --prefix scene --ignore-scripts
    python -m playwright install chromium
    python capture60.py 0
    python music.py
    python compose60.py
    python qa60.py export/EP06_螺柱竖直修正版_1080p60.mp4

可用 `CHROME_BIN` 指向支持 WebGL 的已装浏览器。原生源帧按文件和时间戳可续渲；用同一工作目录改画面前先复制保留旧版本。全片只在源帧完成后合成；`run_final.sh` 是有自动等待、无现成音轨时生成的执行示例。验证逐帧记录产出在 `source-frame-manifest.json`，分辨率、8639 个帧间隔、全片解码和 144 秒均查。

快速验连续性和聊天，可只出 `python capture60.py 0 top-reference side-reference wide-reference wide-end` ，再试 `python compose60.py still 15 24.8 53 85 142`。要改下一期，先对照使用人批准的上期成片与固定素材，保持相同工位、人物、灯、相机和工具；用户只点名一个零件时，别顺手换别的。
