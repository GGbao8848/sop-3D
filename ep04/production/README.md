# EP04 制作笔记｜下一期从哪里接着做

[口播整理稿](narration.md)按原声分段；[字幕](captions.srt)按发布画面的 29 组文字和原换行整理。两份文本用途不同，别拿字幕的起止时间当逐字发音时间。

**只有仓库也能跑三维场景、重渲镜头、叠字幕。** 要还原发布版的声音和开头，还需要有权使用的上集回顾画面（前 6.5 秒）及完整成片声轨。仓库不放成片、回顾素材、原始录音、配乐、产线影像或私有工作记录。

## 先看原片怎么剪

发布版是 4:3，960 × 720，30 fps，136.4 秒，共 4,092 帧。场景程序以秒为单位，**不在回顾结束后重新计时**。帧从 0 计，区间含首帧、不含尾帧。SRT 的时间来自逐帧检查已发布画面中可见的字幕（含淡入淡出），四舍五入到毫秒；SRT 不保存字形、底板或淡入淡出效果。

| 原片秒数 | 画面和检查重点 |
| --- | --- |
| 0–6.5 | 上集回顾，帧 0–194。它不在三维程序内；第 1 条字幕跨过切点。 |
| 6.5–12 | 第 195 帧切入双机位工位。直接运行程序时，从 0 秒开始就是该工位。 |
| 12–26 | 顶部俯拍，交代四颗螺柱和手对红灯的遮挡。 |
| 26–34 | 第二台摄像头从左前方移到工作台左侧中线。 |
| 34–44、44–55、55–65 | 从侧面亮灯近景切到较宽视角，说明位置、高度和两机分工。 |
| 65–80 | 回到全景，展示 SAM3 标注和单类工具检测的说明卡。 |
| 80–96 | 侧面近景，区分黄色旋钮与下方红灯。 |
| 96–114 | 98 秒开始逐颗操作。程序判定点为 98.62、101.12、103.62、106.12 秒，最后出现 SOP PASS。 |
| 114–119、119–132 | 回到全景，说明模拟结果和下一步验证。 |
| 132–136.4 | 片尾“让红灯说话”，末句字幕持续到终点。 |

重剪样片保留了原片的前 195 帧回顾和完整声轨，随后使用新工位渲出的对应时间画面，按原时点叠回字幕。为减小样片体积，主要动作按 15 fps 取样，静止段复用画面，最终按 30 fps 封装。下面是方便复用的**逐帧渲染方案**，不会逐像素复现压缩样片。

## 复用场景，再改时轴

1. 从 [scene.js](../scene.js) 进入。保留工人 → 绿色操作台 → 独立电脑桌的关系、顶部俯拍和左侧看灯的分工。尺寸、机位、分镜 `SEGS` 与时长 `timeline` 在 [layout.js](../layout.js)；侧机移动和镜头在 [cameras.js](../cameras.js)。
2. 新动作先改 [sequence.js](../sequence.js)，然后对齐 [main.js](../main.js) 的镜头、亮灯逻辑与提示卡时间。集数、标题和片尾文字还在 [index.html](../index.html)。不要只改总时长。
3. 下一期先定新口播和录音，再重新对齐新字幕、回顾长度、镜头及动作。不要把 EP04 的判定时间或模拟通过画面当成新的实验结果。

## 预览、渲染、合成

以下命令均在 `ep04` 目录执行。需要 Node.js 22、支持 WebGL 2 的 Chrome；合成时用带 `libass` 的 FFmpeg，并安装可显示中文的字体。

```powershell
npm ci
npm run serve
```

打开 [按分镜播放](http://127.0.0.1:4173/?play)、[实看第 4 颗亮灯](http://127.0.0.1:4173/?t=106.79) 或 [自由检查工位](http://127.0.0.1:4173/?inspect=overview&t=125)。网页只播程序画面和状态标注，不自动加载录音或 SRT。

在另一个 PowerShell 窗口中运行；Chrome 不在默认安装位置时先设置 `CHROME` 环境变量。两个脚本都会自行启动临时服务。

```powershell
$env:OUT = "frames-ep04"
node render.mjs stills 18 30 38 106.79 125
$env:FPS = "30"
$env:START = "0"
$env:END = "136.4"
node render.mjs video
```

[render.mjs](../render.mjs) 输出 **1440 × 1080 的 JPEG 序列**，不是 MP4。完整一轮是 `f00000.jpg` 到 `f04091.jpg`。默认只到第 46 秒，且会跳过同名帧；改过模型或灯光后，请换一个空的 `OUT` 目录。

只想重做四点检测段，在相同 `OUT` 下运行 `node render_range.mjs 96 114`。此脚本固定 30 fps，按**整片绝对帧号**覆盖 `f02880.jpg` 到 `f03419.jpg`（540 帧）。单独预览该段时把 FFmpeg 图片输入的 `-start_number` 改为 `2880`，并限制 `-frames:v 540`。不要用普通渲染脚本的非零 `START` 覆盖整片，它从 `f00000.jpg` 重新编号。

**无需外部素材：** 把程序全景起头的画面和字幕合成无声样片。假设输出目录仍为 `frames-ep04`。

```powershell
ffmpeg -framerate 30 -start_number 0 -i frames-ep04/f%05d.jpg -vf "subtitles=production/captions.srt" -frames:v 4092 -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart out-silent.mp4
```

**另有回顾和声音：** 在本地准备 `recap.mp4`（至少 6.5 秒、4:3、无字幕）与 `mix.wav`（从整片 0 秒开始、含回顾的 136.4 秒完整混音）。在剪辑软件中，用回顾覆盖前 195 帧，保留第 195 帧起的三维画面，SRT 与混音都从整片 0 秒导入。也可直接运行：

```powershell
ffmpeg -framerate 30 -start_number 0 -i frames-ep04/f%05d.jpg -i recap.mp4 -i mix.wav -filter_complex "[1:v]fps=30,trim=end_frame=195,scale=1440:1080,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[a];[0:v]trim=start_frame=195:end_frame=4092,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0,subtitles=production/captions.srt[v]" -map "[v]" -map 2:a:0 -t 136.4 -r 30 -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -movflags +faststart out-mixed.mp4
```

如果回顾画面已经带字，**不要直接套用第二条命令**：在剪辑软件里把第一条字幕的起点裁到 6.5 秒，保留它到 6.9 秒的尾部，其他字幕不动。最后检查 6.5 秒是否重字、四次亮灯是否与口播对齐、片尾最后一句有没有被截掉。
