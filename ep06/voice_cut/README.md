# EP06-VO-01｜我带 GPT-6.3 进了趟车间

**这份是小宋本人确认的原声剪辑工程**。成片 144 秒，1080×1080 / 60p，8,640 帧，48 kHz 立体声。上一层的无口播预剪只作历史参考；这一版有 **41 段画面、6 轮模拟对话、59 个口播片段、63 条同步字幕**。EP07 在原工程的副本上做，不重建人物或整套工位。

## 从哪里接着剪

1. 锁定同一 Git 提交的本目录和上一级完整 [scene](../scene)。在本目录执行 **python check.py**，按 [locks.json](locks.json) 检查实用的 20 个源文件和捕捉计划。它们和原始已确认场景提交 **3d2b82c69d5be1e6c46799a488d2279e5d0961a5** 相同。标记用 [ep06-sheet.js](../scene/ep06-sheet.js) 的 11 银 + 9 黑虚构点，不能用旧四点。螺柱锁在工件法线上；套筒可以倾，螺柱不能跟着动。
2. [timeline.csv](timeline.csv) 是成片的逐段时间和帧号，区间左闭右开；[render/cut.py](render/cut.py) 中 pick(t) 是实际执行的时间线，读取同目录的 compose60.py 作为镜头函数库。改镜头、聊天节点或状态条时应改 pick(t)，不是在上一层无声预剪上改。首组画面：工具动作、双机位、部署出框、灯亮、回放复核、发出第一条标定指令，再回上集。结尾保留协作过程和仍需实测的延迟，不声称演示已在产线验收。
3. [narration.md](narration.md) 按成片时间标记原话；[clean.csv](clean.csv) 是净剪声音的片段位置；[render/layout.py](render/layout.py) 把 15 段叙述放回 144 秒的画面，导出 [voice_cut.csv](render/voice_cut.csv) 和 [同步字幕](render/EP06_原声版.srt)。正文、转场及留白以本人确认的语气为准。[dialogue.json](render/dialogue.json) 仅为重构；附件由 cut.py 从模拟场景生成。实际字体 Noto Sans CJK SC，由系统提供。
4. [music.py](render/music.py) 是本集程序合成的原创底乐与提示音；[soundtrack.py](render/soundtrack.py) 设置这一版的点击、划入、发送、回执和人声避让。没有车间底噪或第三方歌曲。人物的 CC0 头网格及设计说明见 [NOTICE](../scene/NOTICE.md)。
5. [covers](covers/) 直接保留**已交付的**两张 JPEG、各自的无字底图和原排版代码。进入 covers 运行 python covers.py 会写到 export，不覆盖两份原图。封面是独立的历史排版素材，不要把封面上的人物、布光误作 EP07 的三维基准。字体为系统 Noto Sans CJK SC 和 Inter Bold；可设 NOTO_DIR 与 COVER_INTER。
6. [locks.json](locks.json) 的 master 条目锁定本次确认成片（20,267,298 字节）。与本人私存的 MP4 核对 SHA-256，再拿它作为下一集参考。此公开分支不含视频分卷、原始录音、原录音切点或独立干声。

## 从源文件复现

Python 3.12、FFmpeg 7（本次用 7.1.6）、Node.js 24、Chrome/Chromium。依赖锁在 ../requirements.txt 和 ../scene/package-lock.json。先进入 ep06 按上级 README 安装依赖，再运行 python capture60.py 0。没有特殊镜头插帧，源姿态按 1/60 秒取样，解释、比对、滚动阅读时保留有意的静止。若已有同版 497 张源图及对应元数据，跳过这一步。source-frame-manifest.json 保存交付所用原帧指纹；python check.py --rush 仅用于核对同一批原始底片，不同 GPU 或编码库重渲的像素未必相同。

在 ep06/voice_cut 目录执行：

    python check.py
    python place_frames.py
    # 私有包已有 clean.wav；若需要从授权原录重做剪辑，旁边须有本人的 edit.csv，再运行：
    # bash prepare_voice.sh private/original.m4a
    cd render
    python layout.py
    python cut.py trial
    python soundtrack.py
    python cut.py
    bash finish.sh

公开工程不需要声音即可生成、检查画面；重做原版混音须使用本人保存的 48 kHz 单声道 clean.wav。若换新一集，重新定 edit.csv、clean.csv、layout.py 分组与字幕，不能将上一集的干声当通用素材。voice.py 读源时间、交叠与停顿，prepare_voice.sh 处理 48 kHz、24 位、限幅和可试听 AAC。finish.sh 检查解码、帧数、时长和全部帧的呈现时间戳。各平台可直接运行脚本中的 FFmpeg / Python 步骤，不依赖 Docker 或 WSL。先备份，永远另存下一集。
