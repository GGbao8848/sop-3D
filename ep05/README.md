# EP05｜用 AI 把车间录像变成检测模型

本页对应 **2026-12-14 发布版**，不是「亮了六次，漏了哪颗？」的六点工位旧稿。发布版主线：采集录像 → GPT-6.3 Astra 抽帧去重 → SAM3 提示词标注、人工修正 → Codex 分训练和测试、训练、回放验证。点位标定只在片尾预告。本集找到的是工具，不代表已经识别了每一颗螺柱。

## 发布版制作包

- [最终口播](production/published/narration.md) · [同步字幕 SRT](production/published/captions.srt)
- [人读时间线](production/published/timeline.md) · [可编辑时间线 JSON](production/published/timeline.json)
- [预览渲染脚本](production/published/render_preview.py) · [复用说明、字体授权和发布文案](production/published/README.md)
- 复用素材：[Three.js 工位源码](../ep04/README.md) · [模拟侧拍、俯拍和工具图](resources/representative/README.md)

发布版是 1:1、30 fps，约 2 分 04 秒。字幕来自交付文件；画面编辑轨根据稳画成片复核重建。仓库不附发布成片、原声、现场素材或内部数据。

## 早期方案（不是发布版）

[六点工位口播旧稿](production/narration.md) · [旧版模拟事件表](production/events.json) · [旧版分镜](production/shots.md) · [旧版回放](replay.html)。这些文件保留用于回查，不作为下集制作依据。
