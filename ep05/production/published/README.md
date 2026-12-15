# EP05 · 发布版制作交接

- [最终口播](narration.md)是按发布版字幕整理的原声台词；[字幕 SRT](captions.srt)保留交付时的 42 条原始时间码。
- [时间线表](timeline.md)可直接阅读；[时间线 JSON](timeline.json)用 30 fps 的整数帧编辑，区间左闭右开，覆盖 0 至 3734 帧。画面及提示音切点来自成片复核与重建，不是原生剪辑工程；提示音和台词不应铺满聊天展示时段。
- [预览脚本](render_preview.py)使用已公开的模拟工位参考图，还原剪辑结构、对话卡片、重复帧删减、提示词、双机位对照、字幕和合成提示音。它渲染的是**静帧编辑预览**，不是原发布视频的三维动作、转场或音轨逐帧复刻。需要重新制作运动镜头时，从 [EP04 Three.js 工位](../../../ep04/README.md)起步，按 [时间线](timeline.md)替换镜头；旧版六点工位轨不是模板。
- 横封面 4:3、竖封面 3:4，均以 Three.js 亮灯镜头为底，单行「AI 教机器认工具」。中文使用 Noto Sans CJK，封面英文字样可用 Inter；两者均为 SIL OFL 1.1（[Noto 授权](https://github.com/notofonts/noto-cjk/blob/main/Sans/LICENSE)、[Inter 授权](https://github.com/rsms/inter/blob/master/LICENSE.txt)）。这里只链接授权，不附字体文件。

## 复用方法

保留仓库目录结构。在仓库根目录运行；需要 Python 3、Pillow、FFmpeg（启用 libass）及已安装的 Noto Sans CJK SC。非默认路径用 `--font /path/to/font.otf` 指定气泡用字体，同时将 Noto Sans CJK SC 安装到系统供 FFmpeg 渲染字幕。

```bash
python ep05/production/published/render_preview.py --check
python ep05/production/published/render_preview.py --size 540 --output ep05-preview.mp4
```

默认只有合成提示音。已有合法本地音频时可传 `--voice`（必须先按 SRT 和留白对齐）和 `--music`（轻音乐，不用车间底噪），或用 `--size 1080` 另导一份。请勿把原声、成片、车间素材、真实对话、标注包、模型权重或内部地址提交到公开仓库；默认素材与消息附件缩略图都是模拟道具。

## 发布信息

- 标题：GPT‑6.3 Astra用十几段车间录像训练检测模型
- 文案：十几段录像，AI 先挑掉重复画面，我用 SAM3 标工具，再交回 Codex 训练和检测。还有一组故意拍的干扰：不该查的位置，人工故意去检测形成干扰画面。
- 标签：#GPT63Astra #AI实战 #Codex #SAM3 #机器视觉
