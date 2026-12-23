# 造景贴纸镊子设计工作室

**v0.1.0　·　DSH 项目版　·　三款固定模板**

![直镊、海豚夹、金羽镊的复古花卉试排](.dsh/skills/tweezer-design/assets/three-models.png)

这是用户底图上的分层试排。底图来自用户，花枝由本次图像模型原创绘制，在 Inkscape 中等比置入。花卉会跟着各款宽度和方向改变。没有用生图模型重画轮廓。图中细茎在实际产品上能否保留仍待验证。

[分层 SVG](examples/floral/collection.svg)　·　[原尺寸整张预览](examples/floral/collection.png)　·　[检查结果](examples/floral/report.json)　·　[图文设计指南](.dsh/skills/tweezer-design/references/atlas.md)

## 第一次使用

在存有 bundle 的文件夹运行以下命令。已克隆时直接从项目根目录启动自己的 DSH。

```shell
git clone tweezer-studio-v0.1.0.bundle tweezer-studio
cd tweezer-studio
dsh
```

这是带历史和标签的完整本地项目。相同名称的旧目录请保留，选一个新的目标目录。克隆时的 origin 指向本地离线包，无法直接用它发布更新。没有配置任何联网仓库。

给 DSH 发送以下内容。

> 加载项目的 tweezer-design。先查看用户的原始底图和三款试排，按原顺序复现一次离线花卉套版。再为金羽镊做“退潮后的蓝色海岸”，从参考中只迁移图底关系，用三种不同剪影和留白组织方式，在试排区内编译三份 Prompt。先给我看构图差异和报告，暂不调用付费模型。

换成真实任务时可以这样说。

> 用 tweezer-design 为海豚夹做“初夏青梅”。参考我给的图，先说清楚会保留哪两个视觉关系、舍掉什么。确认已接入的 Image 2.6 后做三案概念图，我选定再重绘独立透明原画、套入固定底图、交分层 SVG 和预览。没接通就留下真实待执行任务。

项目入口在 [.dsh/skills/tweezer-design/SKILL.md](.dsh/skills/tweezer-design/SKILL.md)。DSH 未自动发现时先确认当前目录正是本项目根，核对本地 Skill 提供程序，也可以要求直接读取该入口并按相对路径打开图片。[DSH 官方加载规则](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.zh.md)

## 一张图怎么成为可用经验

![从花瓣到风筝的造型转译](.dsh/skills/tweezer-design/assets/cross.jpg)

保留“悬挂、递进、折面露底”。把弧茎改成飘带，圆瓣的缺口改成折纸的锐角。新的题材既不用出现原图的花，也不需要复制同样的位置。

![四行构图练习](.dsh/skills/tweezer-design/assets/study.jpg)

第一行靠一大一小和其间空白建立层级。第二行用连续的茎组织视线。第三行用停顿区分两组。第四行刻意等距，让人比较机械重复会牺牲什么。见[狭长构图手册与坐标](.dsh/skills/tweezer-design/references/composition.md)。

另一个例子从深色与留白的关系出发。在金羽镊同一轮廓内，试着分别用一汪潮池、一条潮沟和两组水痕描述退潮。这里仅完成了方案与五个画框的校验，未调用生图。

[海岸三案与 Prompt](examples/shore/proposal.md)　·　[结构化方案](examples/shore/brief.json)　·　[三条生图任务](examples/shore/concepts.json)

## 命令和环境

| 任务 | 需要的环境 | 可以拿到什么 |
|---|---|---|
| 看现成案例 | 图片查看器或矢量编辑器 | 三款预览和可移动的独立画层 |
| 新建、校验、编译 | Python 3.10 及以上，标准库 | 结构化方案、三条模型任务及入选后的图层任务 |
| 生成新图 | DSH 内实际配置的生图工具，优先使用用户的 Image 2.6 | 概念图及透明素材。项目不含账号、网络代理或虚构 API |
| 套版、检查 | Inkscape 1.4 与 ImageMagick 7 在 PATH 中 | 分层 SVG、PNG 和检查报告 |
| 实寸校样 | 已核准的毫米 SVG、可印区、供应商规范 | 校样 PDF。当前 WebP 模板仅做像素预览 |

离线复演只读取随包文件。以下命令以 Windows PowerShell 为例。在 macOS 或 Linux 上将 py -3 替换为 python3。重跑请换一个新的输出目录。

```powershell
py -3 .dsh/skills/tweezer-design/scripts/collection.py jobs/flower-01
py -3 .dsh/skills/tweezer-design/scripts/studio.py new jobs/shore-01 --model golden-feather --theme "退潮后的蓝色海岸"
Copy-Item examples/shore/brief.json jobs/shore-01/brief.json
py -3 .dsh/skills/tweezer-design/scripts/studio.py plan jobs/shore-01
py -3 tests/check_models.py
```

[命令与模型交接](.dsh/skills/tweezer-design/references/run.md)　·　[印前要求](.dsh/skills/tweezer-design/references/templates.md)　·　[筛选与迭代](.dsh/skills/tweezer-design/references/review.md)

## 用 Git 管理升级

- **模板**。标签 template-v1 标记用户原始 WebP、无损解码副本和位置数据。这个标签只保存模板基线。完整可运行版本从 v0.1.0 开始。实测尺寸变化时建新分支和新标签，保留来源与复核记录。
- **设计规则**。按一次设计假设开一个分支，例如 git switch -c design/shore-v2。在相同款型和同一组参考上只改一个变量。用 git diff 审查文字与坐标差异，PNG 以并排预览比较。
- **入选作品**。jobs 默认只保存在本机。挑选后把可公开给仓库成员的 brief、任务、判断、原画与校稿复制到 cases/主题/版本/，用 git add 明确列出文件后再提交。保留链接图和授权信息。作品发布与工厂打样分开标记。
- **隐私**。模板和案例图已经包含在本地历史中。建立远端时先确认访问范围。私有参考、批量废稿与 .env 不应提交。新增远端或推送须由仓库持有人决定。
- **来源**。assets/templates/original.webp 为用户提供的固定原件。图册、素材与竖版概念图是这次生成的示例，并非往期搜索的原图或真实商品摄影。整套试排只检验构图和文件操作。未对真实 DSH、用户 Image 2.6 或工厂实物进行联调。
