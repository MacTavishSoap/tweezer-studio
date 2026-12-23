# 执行手册
> 仅限旧版试排或毫米厂模。当前内置三款整件交付统一走 [完整流程](production.md)，生图前必须先过 [工具预检](tools.md)。

新建任务与编译提示词只需 Python 3.10+ 标准库，已包含 WebP 的无损 PNG 置入副本。像素套版用 ImageMagick 7 的 magick 与 Inkscape 1.4，先检测环境。Windows 可用 py -3 和 inkscape.com。只读可信的静态底图。下面以 K 为工作目录，J 请替换为本次新项目绝对路径，带空格的路径要加双引号。

## 一款一轮

1. `python scripts/studio.py new J --model straight --theme "海风灯影" --ref "/path/ref.jpg"`。型号 straight、dolphin、golden-feather。仅主题省 --ref，仅图省 --theme，多个 --ref 依次传入。创建 input.json、锁定底图副本、空白 brief.json。若本机没有命令行工具，按同样结构写提案。
2. 填写 J/brief.json。参照 [样例字段](../assets/demo/brief.json)，竖条样本只借字段。三款用 [位置表](../assets/templates/models.json) 与 [构图表](composition.md)。有参考图时在 evidence 注明 ref-01 等证据。仅主题时标“设计假设”。style 跨三案共享。product.craft 记录工艺假设，不能要求模型画出生产遮罩。
3. 写 ABC 三案。focus、flow、rest、risk 是焦点、动线、留白、风险。layers 按从底到顶排序，每层填唯一 id、role（graphic / secondary / pattern / accent / base）、box、draw。box 是 [左,上,宽,高]。像素模板可填 turn 顺时针旋转 0、90、180、270 度，默认 0。底色可由底图提供，满版上色另需已确认的完整印面。
4. `python scripts/studio.py plan J`。读取输出路径 plans/版本号/concepts.json，逐条执行三案任务。output 相对于 J。把真实 PNG 存到指定位置。只需一案则只执行该案。命令生成任务，当前 Agent 调用模型。
5. 按选择执行 `python scripts/studio.py choose J B --reason "实际选中依据"`。打开 selection.json 中的 tasks，reference 指向概念稿，按 [生图指导](generation.md) 重绘透明原画到每条 output。重抽前先归档，修改 brief 后重新 plan。旧画仍合用时记录来源并复用。
6. `python scripts/studio.py proof J`。生成独立 proofs 版本目录，含 REVIEW.svg、REVIEW.png 和 report.json，仅毫米模板有校样 PDF。检查报告和预览，人工调整保留新副本。
7. 同系列三款都完成后执行 `python scripts/collection.py 新目录 直镊报告路径 海豚夹报告路径 金羽镊报告路径`。参数为三份 report.json 的完整路径。合并校验模板、顺序、图层及原始输出指纹，外部改稿另行人工合版。

## 其他入口

- `python scripts/collection.py 新目录` 不给报告时，从原图和随包示例装配三款，输出 collection.svg、整图 collection.png、局部 detail.png、report.json。无需生图额度。
- `python scripts/studio.py demo 新目录` 复演虚拟毫米条，带示意 PDF。与三款实物无关。
- `python scripts/studio.py new J --template "/path/厂模.svg" --theme "海风灯影"` 用已确认的毫米模板替代 --model。纯构思时二者皆省，坐标 0–1，不能执行 proof。
- 失败只重做受影响环节。费用权限、底图或工具缺失时保留待办，完成其余工作。不能假设 DSH 存在固定生图命令、API 地址或已安装的设计软件。
