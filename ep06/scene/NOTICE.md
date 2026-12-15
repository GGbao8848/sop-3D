# EP04 · 操作员模型 / Operator asset notes

## MakeHuman hm08 头部

`head-data.js` **仅包含** MakeHuman 官方发布的 hm08 基础网格中头部的顶点和面数据。原始网格由权利人以 [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) 发布。许可见 [官方 LICENSE.md 的 C 节](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md#c-the-license-for-the-bundled-assets) 及下列源文件开头的声明。

- [上游 OBJ 文件，固定版本 3c701a8e52f09e69922e8b598d23be2d7dfc49e3](https://raw.githubusercontent.com/makehumancommunity/makehuman/3c701a8e52f09e69922e8b598d23be2d7dfc49e3/makehuman/data/3dobjs/base.obj)
- SHA-256: `8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c`
- Copyright (C) 2020 Data Collection AB, https://www.datacollection.se
- Copyright (C) 2020 Joel Palmius
- Copyright (C) 2020 Jonas Hauquier

本工程从 `body` 面组单独截取头部，翻转朝向、调整比例和原点、量化到 0.01 mm，并重排索引。保留 4,246 个顶点与 4,222 个四边面。生成数据保存在本地，不需要模型 CDN、MakeHuman 安装或在线请求。可选重建方法：将上游 OBJ 存到项目外，在此目录执行 `node prepare-head.mjs /path/to/base.obj`。工具会先校验上述 SHA-256，再重建本地数据模块。

本项目未包含 MakeHuman 应用程序、AGPL 程序逻辑或第三方服装。工装、手套、鞋帽、护目镜、口罩、动作和几何转换脚本由本项目自建。上述 CC0 声明仅对应所引用的 MakeHuman 网格数据，不表示整个仓库按 CC0 授权。
