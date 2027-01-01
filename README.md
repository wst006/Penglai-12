# 蓬莱 · 海上十二洲

一个可自由飞行、乘舟、步游的 Minecraft Java 26.4 仙境。开场在东海问津舟上，向北看过双峰，最远的那道屋脊属于无极殿。游戏内输入 **`/function pl:guide`** 打开可点击的十二洲导览。想沿路线走，可反复调用 `/function pl:next`。用 `/function pl:home` 回船。

## 从 GitHub 获取作品

下载下方的世界 ZIP，在目标实例的 saves 下解压。要浏览本地交互图卷，请下载整个仓库并解压后打开 HTML。完整工程压缩包、原始日志和已展开的世界目录仅保留在制作机器上。

![扶桑日出](previews/40.png)

## 授权与视频创作

- **通用代码** 采用 [MIT](LICENSES/MIT.txt)，允许商用，复制时保留许可及版权声明。
- **地图及专属设计** 采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)。欢迎署名后非商业分享，注明改动，发布改编作品时依协议相同方式共享。
- **自行拍摄和直播** 注明《蓬莱·海上十二洲》、wst006 和 https://github.com/wst006/Penglai-12 后，可获得平台创作激励、广告分成和直播打赏。商业服、地图销售和品牌广告请另行联系。
- **影片与配乐** 《雨入蓬莱》和《海上有仙山》单独管理。详见 [授权范围](LICENSE) 和 [视频特别许可与署名示例](COPYRIGHT.md)。

本项目使用 OpenAI Codex 辅助制作，属于玩家作品，非 Minecraft 官方产品，未经 Mojang 或 Microsoft 批准，与两家公司无关联。

## 制作机器上的安装记录

启动器选择 **26.4 fabric**，进入单人游戏，选择 **蓬莱 · 海上十二洲**。首登建议先给远景几秒时间。创造模式，和平难度，开启命令。推荐 24 至 26 区块视距、模拟距离 8、亮度 90%、视野 70°，关闭原版云层。

独立目录为 `D:\Microsoft_MC\versions\fabric-loader-0.20.1-26.4\saves\Penglai_12`。仅新建该目录。安装完成时全套 82 个文件与未游玩原件相符，见 本地 reports/install.txt。本机无需再解压。之前的世界、设置和模组均保留。

## 从这里开始

- [实机图卷](海上十二洲·实机图卷.html) 可用浏览器离线打开，用方向键或缩略图浏览。附原图、机位和游览指令。移动图卷时请保留相邻的 previews 文件夹和两张地图。
- [十二洲舆图](十二洲舆图.png) 按实际区块的地表生成，标有北向、网格和落点。另有 [离线鸟瞰](十二洲鸟瞰_离线.png)，按存档三维体素绘制，使用简化材质，深色留边为预生成范围之外。
- [中文游览指南](游览指南.md) 收录游线、十二洲坐标、访幽指令和七种时景。[视觉设置](视觉设置.md) 区分原版造景、可切换效果和外部光影。
- [兼容性与性能](reports/验证报告.md) 记录测试条件、结果与局限。[视觉复核](ART_REVIEW.md) 说明实拍后重做的内容。[后续清单](TODO.md) 记录尚有提升空间的部分。

## 备份与异机安装

[世界 ZIP](蓬莱·海上十二洲_Java26.4_Fabric.zip) 在未游玩存档的 82 个原始文件之外附带 4 份授权文件。备份只含一层 Penglai_12。关闭目标游戏，将整个文件夹复制到该实例的 saves，使层级为 `saves/Penglai_12/level.dat`。若有同名目录，请把新副本改名，避免覆盖进度。保留内置 datapacks 目录。ZIP 校验见 [archive.sha256](reports/archive.sha256)，另有原始 82 个游戏文件的 [SHA-256 清单](reports/world_hashes.json)。

世界采用原版方块及随存档加载的数据包，不要求额外安装任何模组或材质。工程包中不含游戏客户端、账户资料、光影与第三方模组。若解压完整工程包，请用其中独立的世界 ZIP 还原游玩副本。

## 重建与核验

Windows x64，Python 3.12，NumPy，Pillow，MinGW-w64 g++ 13，实机测试另需 JDK 25 和本机正版游戏安装。根目录 PowerShell 中运行。请给每次重建一个未占用的路径。

```powershell
$py = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
& $py src/build.py --out work/NewIsles
& $py src/audit.py work/NewIsles
& $py src/atlas.py work/NewIsles --aerial
$env:PYTHONPATH='src'
& $py tools/routes.py work/NewIsles
```

若常用 Python 已有依赖，可把第一行写成 `$py='python'`。build 自动编译本地工具，固定种子生成地貌、光照、结构、实体和函数，并执行落点与步行检查。atlas 使用 Windows 字体，把舆图和鸟瞰写到存档的父目录。世界图标由实拍 05 中的山门和殿阁裁成，可用 Pillow 将同一机位的原图裁取像素区域 (150,55) 至 (1140,1045)，缩放为 64²，另存为新副本的 icon.png。地图内容可重建，区域时间戳与压缩包字节会随生成时间变化。请保留数 GB 内存余量。

[客户端摄影说明](clientlab/README.md) 描述拍摄和复开。Java 解析器在 src 目录用 `python java_setup.py Inspect ../work/NewIsles` 调用，只对测试副本运行，它会创建 session.lock。tools/archive.py 校验并独占创建发布 ZIP。发布图卷使用 tools/gallery.py 读取实拍工作目录，镜头清单见 tools，最终取景数据见 [frames.json](reports/frames.json)。

## 题记

> **东海之东，不知几万里，有山浮于沧溟之上。**
>
> 其峰上接星汉，其根下临归墟。白云为阶，明月为灯，飞泉自九天而落，长桥横亘于虚空。
>
> 有神木焉，枝可栖日月，叶可覆山河。
>
> 有苍龙焉，出则万海翻涌，隐则群山寂然。
>
> 有仙宫十二重，白玉为阶，黄金为瓦，风过其间，万铃齐鸣。
>
> 山中桃花千年不谢，石上棋局万载未终。
>
> 世人乘舟而往，或终其一生，不得一见。
>
> 然偶有风清云散之时，遥见天海相接之处，万峰浮空，霞光万丈，白鹤数行，翩然而过。
>
> **世人谓之蓬莱。**


