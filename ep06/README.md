# EP06 · 让电脑认准我查了哪颗螺丝

1:1｜30 fps｜1080×1080｜144 秒（4320 帧）｜画面剪辑版，音乐及音效已合成，未加人声。不是剪映或 PR 文件；这里是可修改、从零生成的 Python + Three.js 原工程。

- 三维工位沿用本仓库 EP04 的公开模拟场景。scene/sheet.js 为原创虚构板件，scene/layout.js 为虚拟坐标，scene/fixture.js 定义螺柱及反射材质。11 个银色示范目标和 9 个哑黑干扰的排列、孔位、反光均非真实产品。9 个干扰为零基索引 4、12–19。头、螺纹、座全部使用各自的外观材质，仅供观众辨别，不能作为实际算法规则。
- scene/shots.html / plates.py：本机环回服务，只提供三维场景。通过 Three.js 生成 201 个中间画面和投影坐标。flow.py：4 个动作 × 两个机位，光流过渡。cut.py：22 个实际剪辑段、运镜、跟踪、气泡、版本对照、复核状态和编码。timeline.csv 描述片段；改时间请同步改 cut.py 里的 cuts 和 music.py 里对应的落点。备用口播见 voice.md。
- dialogue.json 为可直接修改的四轮对话。首轮问题为用户指令的节选并整理标点，后续为剪辑重构；所有 AI 回答只是转述、不是逐字日志，也不代表已完成独立实测。模拟附件从 scene 中生成，不含真实图片。
- music.py 为原创合成配乐与按键、提示、转场声，无采样。环境变量 STEMS=1 可另出两个 WAV 分轨。所有截图、聊天、匹配、勾选、延迟都为叙事模拟，非算法实测、真实录像或客户资料。动作只演示部分编号，不代表其余点位实际是否通过。延迟按剪辑节奏表示，原因待查。
- 不含视频成片、原声、图纸、现场素材、模型权重、第三方字体或依赖包。Three.js 由 npm 按 MIT 许可安装；字形使用 Noto Sans CJK SC（OFL 1.1），须自行安装对应字体。软件分发时请单独核对相关依赖许可。

## 重建

在此目录运行。参考环境：Python 3.12、Node 24、FFmpeg 7（含 libx264、AAC）以及支持 WebGL2 的 Chromium。FFmpeg、npm、Python 需在 PATH 中。应用场景文件无需外部网络。依赖安装需联网或自备离线缓存。

    python -m pip install -r requirements.txt
    npm install --prefix scene --ignore-scripts
    python -m playwright install chromium

默认使用 Playwright 自带 Chromium；可用 CHROME_BIN 环境变量指向已有 Chromium 或 Chrome 可执行文件。参考渲染使用 Chromium 138 的软件 WebGL。字体目录默认 /usr/share/fonts/opentype/noto，可设置 NOTO_DIR 指向含 NotoSansCJK-Regular.ttc 和 NotoSansCJK-Bold.ttc 的目录。指定其他环境变量时，Windows PowerShell 例：$env:NOTO_DIR='D:\Fonts'。

    python plates.py smoke 1200
    python cut.py still 13 23.9 53
    python plates.py render 1200
    python flow.py
    python music.py
    python cut.py

smoke 两条命令只检查三维件和若干画面，无需先跑全片。完整输出为 export/EP06_人和AI怎么一起干活_1080p.mp4。画面快速检查可运行 python cut.py inspect，抽样图在 work。设置 JOBS=2 可降低并发。三维关键帧 1200×1200，SIZE 默认 1080。可先运行 python plates.py preview 1200 验证全板视角；另执行 python plates.py cover 1200 和 python covers.py，可生成 1440×1080 与 1080×1440 封面。“GPT” 字形使用 Inter Bold（OFL 1.1），可通过 COVER_INTER 指定；未安装时使用 Noto 的拉丁字形。不同浏览器、字体版本及平台可能有轻微差异。

重渲规则：几何、灯光和主镜头改动时请在新目录重跑全部步骤，以免复用 rush 中的旧帧。只改字幕或节奏，可沿用 rush/ 与 tween/，执行 python cut.py。改音乐则重跑 music.py 和 cut.py。可用 ffmpeg -v error -i export/EP06_人和AI怎么一起干活_1080p.mp4 -f null - 检查全片解码。
