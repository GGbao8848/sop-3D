# 此版实际使用的资产
**左检测台、右独立电脑桌的 EP09 是此目录唯一的可运行场景。** 操作员是其中一个必需的普通组件。EP09 定稿沿用了同仓库此前公开的 [operator.js（固定提交）](https://github.com/GGbao8848/sop-3D/blob/01bd27de2e354c831372b2bf50ca24a713f19166/ep04/operator.js)。vendor/operator-lock.json 记录了验收工程中实际使用的字节哈希，启动器只读取这一个模块；不会下载或切换到老场景。网格、动作、工装实际在 scene/scene.js 装配。
 
头部采用 MakeHuman hm08 的 CC0 1.0 网格，保留其[原资产出处、权利人、变换及法律说明](https://github.com/GGbao8848/sop-3D/blob/01bd27de2e354c831372b2bf50ca24a713f19166/ep04/NOTICE.md)。不把第三方许可延伸至全部场景。Three.js 运行库见 THREE-LICENSE.txt。
