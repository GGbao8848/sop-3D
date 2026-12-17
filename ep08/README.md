# EP08｜灯亮了，不算！

第八集的**实际定稿制作源**，从第七集完整工程分支延续，不是用成片反推的工程。这里留的是虚构工位与合成画面，不是车间实录、实际 CAD 或现场验收记录。不含作者录音、任何原声版视频、音源路径、生产现场图、联网设置或模型权重。配乐和动作音为程序原始合成。开头的跳号拦截是模拟演示，同四轮历史回放的耗时对比不代表在线验收。

## 下一集从这里开工

| 要做的事 | 入口 |
|---|---|
| 继续设计模型和工位 | `stable/assets/ep07/scene/`：完整建模、人物、工件、工具、夹具、双摄、灯光。 |
| 新工具、水平握姿和多人动作 | `stable/forward/future.js` 与邻近 `capture.py`；`grip_geometry.json` 是当前坐标的核验。 |
| 保留原工位，比较换件和工具 | `stable/forward/expanded/wide/`：原台面与新示意件的匹配机位。电脑桌、主机、交换机仍用第七集原 `stable/assets/ep07_weak/remote_rig.js`。 |
| 更改证据窗、字幕、镜头次序 | `stable/forward/layout_ep07.py`、`stable/edit.py`、`stable/forward/expanded/original_cut/timeline_original.json`、`captions.json` 和 SRT。 |
| 在剪辑器中接着剪 | 同目录 `EP08_公开复剪时间线.xml`（FCP7 XML），保持真实22段、1080×1440、60fps；两个独立合成音轨，加一条空旁白轨。 |
| 改封面或下集沿用版式 | `covers/` 的横竖定稿、渲染脚本、上集发布版模板。1080×1440、1440×1080。 |

## 五步复现

1. 运行 `python hydrate.py`，原样解包并校验仓库内三套素材（完全离线）。仅准备剪辑可用 `python hydrate.py --pack picture_edit`。分片只为传输；没有私有下载、VCS 外的媒体源，支持 Windows、Linux 和 macOS。脚本不会覆盖修改后的素材。
2. 只复剪成片，在编辑器导入 XML，素材目录是 XML 同级的 `cuts/` 和 `tracks/`。原声轨留空；片段原生已含部分字幕，改字时更新 captions 或 SRT 后重渲，避免叠两层。也可 `python export.py` 快速复现无旁白的画面、配乐和动作音。可用 `--no-audio` 或传已对齐的私有 `--voice`（只本机用，不提交）。
3. 真正重渲镜头：按 `requirements.txt` 安装 Python 依赖（OpenCV、NumPy、SciPy、Pillow、Playwright），准备系统 FFmpeg、Chrome/Chromium 与 Noto Sans CJK Bold。字体默认 Linux 的 Noto 目录，在 Windows/macOS 上用 `FONTDIR` 指向包含 `NotoSansCJK-Bold.ttc` 和 `NotoSansCJK-Regular.ttc` 的目录。运行 `python stable/forward/expanded/original_cut/render_picture.py render skip press`，或不加镜头名渲染全片。
4. 重做3D底片：在 `stable/assets/ep07/scene` 运行 `npm ci`，将 `EP08_SCENE` 指向该场景的父目录，设置 `CHROME_BIN` 为已安装浏览器；在 `stable/forward` 运行 `python capture.py wrench blue duo topduo`。匹配两张原工作台远景由 `stable/forward/expanded/wide/capture.py` 生成。原先11个点位与回放示意的底片是同一虚构工位，已经随库提供精确素材和元数据；使用不同 GPU 重新生成底片时像素可能有差异。工作流是先渲染内容窗，再放版式，不拉伸成片。
5. 要更换封面主画面、保留 EP07 发布版字号位置：依次运行 `python hydrate.py --pack plate_source` 与 `python covers/render_covers.py`。新图会由批准的源模型底片与文本模板重新生成。

建议下期复制这条时间线，然后换工具快照和操作段（先只测一种新工具，不把数据上报等于点位确认）。全量扩展时先复制 `future.js` 的角色惯用手/套筒验算，延续俯拍与侧拍的原始相机视野。版权来源和依赖见 licenses 以及完整建模内的 NOTICE；这些并不对现场照片、CAD 或项目底层公司代码授权。
