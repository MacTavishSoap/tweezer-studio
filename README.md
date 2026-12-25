# 造景贴纸镊子设计工作室 · v0.8.0

DSH 项目版。内含直镊、海豚夹、金羽镊三款固定底图、图例、完整 brief 样本、工具安装指引、离线套版基准和交付核对程序。默认不发起任何图像请求。

## 直接交给 DSH

> 本次主题以我的新输入为准。按 [整件与画法手册](.dsh/skills/tweezer-design/references/unity.md) 分析它独有的视觉关系。在三案中至少有一次拿掉惯用装饰的对照，说明为何该留或删。先按裸印看，尖部顺势，尾端留标。逐案告诉我最强变化发生在哪里，最亮的地方如何接到底色上。只做到离线预审。

v0.8 新案先填写各案的 structure.small_read 和 quiet，再在 challenge.at_risk 标明缩小后最可能混在一起的位置。打开 reviews/案号.small.png 与试排 comparison.small.png，独立记录 small_view、competition 和 hierarchy。保留原版本目录，不改历史表单。

在新建简报内填写 unity、structure 和 binding。多层试排实看 comparison.png 和 without-main.png。审图表记录的构图、亮暗、画法或装饰取舍有一项不成立就退修。代码核验依据是否填写、结论是否放行，图画是否匹配仍由能看图的评审判断。

### 只做主题分析和原画计划

> 读 AGENTS.md，按新版流程处理我的主题。先找出丢掉原作中的所有物件之后仍然成立的关系。比较三种画法，选一案，在实际镊子模板里做三种空间布局。逐案展示底色、花纹、图案、点缀和工艺的取舍，以及最容易被看错的地方。审完计划和分层提示词后停下来，不发单、不生图。

[转译方式、预审示例与退稿对照](.dsh/skills/tweezer-design/references/translation.md) · [实看和反馈](.dsh/skills/tweezer-design/references/review.md)

| 环节 | DSH 做什么 | 哪些结果不能继续 |
|---|---|---|
| 设计 | 先选场景、母题、连续纹样、配色、材质或混合路径。连续纹样可以独立成款 | 没有转译卡、变化或接续关系 |
| plan | 按本题的误读线索扫描整件与独立图层，在 precheck 下分别复核 | 未审当前案，或风险共现且无反证 |
| review | 缩图观察第一眼，比较常见替代款，核对窗口。读取有效 decision 和 blockers | 被误认、吸引力不确定、无法套版或用户退回。高分也拦截 |
| compare / pack | 在原模板比较三底，重新填 review.perception，打包前复核来源批次 | 沿用概念图结论、已失效的选择或未解决的技术问题 |

这些程序检查填报的结构、指令文本和前后记录。它们不能独立看图，也不能证明有人愿意购买。可以三案全退。审稿意见与真实用户意见分开记录。

## 已有失败稿

> 先判定问题是形状误读、缺少选购理由，还是模板上的尺寸和接续失效。前两项回到设计关系并保留原稿。只有套版失败才用已有独立透明原画等比重排，固定底色和款型作比较，最多两轮。只有概念图时不切图、不拉伸，不自动重画。

[整件案例与退稿依据](.dsh/skills/tweezer-design/references/whole-object.md) · [重排与渐变操作](.dsh/skills/tweezer-design/references/finish.md)。更新后先重新 qualify。默认阈值可在后续开发中用认可样本校准。两图相隔再远也不会把中间的空白算作有效覆盖。图片比例没对齐时不要直接测截图。

## 已有满意的原画

把独立透明 PNG 放在项目 jobs 下，告诉 DSH 文件名。调位置和换底色不需要再生图。

> 读取 AGENTS.md 和成图选配手册。使用 jobs/input/wave.png 作为唯一主画，主题神奈川，不要调用生图。离线试三款三色，保住浪爪负形。看完整件选一个，判断是否还需要独立花纹、点缀、图案或特殊工艺。先给我看最推荐的一款和备选底色。交付母稿、分层和复排结果。没有看到原画就说明缺口，不要虚构。

[成图选配手册](.dsh/skills/tweezer-design/references/finish.md) 包括外部原画、已登记批次和自定布局三种入口。完成下文工具校准后，可手动执行以下命令。必须在 compare 后实看，并检查 visibility.json、填写 choice.json 和其中的 review 才能继续。F 和 OUT 代指试排和交付目录。

```powershell
$K = ".dsh/skills/tweezer-design"
py -3 "$K/scripts/finish.py" compare jobs/fit-01 --tail-clear-pct 10 --main jobs/input/wave.png --theme "神奈川"
# 审阅 jobs/fit-01/comparison.png，填写 jobs/fit-01/choice.json
py -3 "$K/scripts/finish.py" pack jobs/fit-01 jobs/out-01
py -3 "$K/scripts/workflow.py" verify jobs/out-01
py -3 "$K/scripts/finish.py" audit jobs/fit-01 jobs/out-01
```

## 从主题开始

- 先为当前主题找视觉证据，分清参考中的必留特征与可以重画的对象。D1/D2/D3 比较媒介、笔触和节奏。选定一个画法后才比较 A/B/C 空间方案。
- 分层原画共享用色、受光、边缘和笔触，各自保留本层绘画指令。概念中的完整叙事、工厂条件、邻层名称和整张概念图不再自动带入。发单前能直接阅读每一层最终文本。专属词检查依赖填写的别名，不能发现所有隐含冲突。
- 每张概念绑定独立审美记录，允许全部退回。六项权重仅作初始参考，程序计算分数并核对记录，不会自动看图或保证美观。
- 旧批次保留原始文件和兼容编译路径。新任务请用 new 重建，勿用旧 brief 整份替换新版文件。项目未包含原始请求日志或本地私有参考。

## 第一次运行

新目录中执行下列命令。已有本地项目时见后文的升级方式。

```powershell
git clone .\tweezer-studio-v0.8.0.bundle tweezer-studio
cd tweezer-studio
dsh
```

**先把这段发给 DSH**

> 在项目根读取 AGENTS.md 和 .dsh/skills/tweezer-design/SKILL.md。仅做离线验收，禁止生图。按 tools.md 自检 Python、Inkscape 和 ImageMagick。缺工具先查路径，已授权安装才安装，否则给出具体命令。运行 qualify，报告实际版本和像素差异。对照整件目标和旧试排解释差异。执行 workflow.py benchmark jobs/kanagawa-check-01，报告 PROMPT_MATCH，并核对每层是否带入其他主体。只查看已配置图像工具的能力说明，告诉我真实的模型标识、是否可传图、是否能返回透明 PNG。没有证据写未知，不发测试请求。

DSH 未自动发现时让它按上述路径读取。项目目录只包含规则、资产和本地程序。账号、DSH 与生图模型由本机提供。没有附带令牌、默认计费入口或臆测的 API 地址。

**正式主题任务示例**

> 用项目流程为海豚夹设计「初夏青梅」。把参考图的弧线转为果实受力方向，重新组织主果、枝条与露底。先调研主题并比较三种画法，选定一个方向再给我三种空间方案和完整逐层指令。先停在 plan，我选定后才准向我配置的 Image 2.6 发单。最终按整件平面图、分层母稿、独立原画、对位层和工艺意图交付，报告 audit 结果。

## 两张图片分工不同

| 视觉目标 | 工具基准 |
|---|---|
| ![整件设计目标](.dsh/skills/tweezer-design/assets/product.jpg) | ![旧版试排](.dsh/skills/tweezer-design/assets/three-models.png) |
| 从柄面底色、局部尺度、留白和材质关系判断完整性。图中产品轮廓不能替代你的三款底图。 | 只验证工具能否复现固定素材的旧排版。孤立贴花缺少整件决策。 |

[艺术指导与字段填写](.dsh/skills/tweezer-design/references/art-direction.md) · [金羽镊连续折纹样本](.dsh/skills/tweezer-design/assets/demo/pleats.json) · [纸灯完整任务](.dsh/skills/tweezer-design/assets/demo/lantern.json) · [审美评审](.dsh/skills/tweezer-design/references/review.md) · [看图转译](.dsh/skills/tweezer-design/references/atlas.md) · [空间规划](.dsh/skills/tweezer-design/references/composition.md) · [软件安装与操作经验](.dsh/skills/tweezer-design/references/tools.md) · [生产步骤](.dsh/skills/tweezer-design/references/production.md) · [打样边界](.dsh/skills/tweezer-design/references/templates.md)

## 离线验收

以下 Windows PowerShell 示例也可交给 DSH 执行。macOS 或 Linux 用 python3，复制文件用 cp。只在缺工具且允许安装时运行 install-missing。新终端重新定义变量。换一个新目录可保留旧工作。

```powershell
$env:PYTHONUTF8 = "1"
$K = ".dsh/skills/tweezer-design"
py -3 "$K/scripts/preflight.py" doctor
py -3 "$K/scripts/preflight.py" qualify
py -3 "$K/scripts/preflight.py" status
py -3 "$K/scripts/workflow.py" benchmark jobs/kanagawa-check-01
py -3 "$K/scripts/workflow.py" new jobs/offline-01 --model golden-feather --theme "纸灯夜行"
Copy-Item "$K/assets/demo/lantern.json" jobs/offline-01/brief.json
py -3 "$K/scripts/workflow.py" explore jobs/offline-01
py -3 "$K/scripts/workflow.py" plan jobs/offline-01
```

神奈川文字回归只需 Python，缺排版工具时也能独立执行 benchmark。查看新批次 plans 下的 directions.json、concepts.json、layers-preview.json。在 layers-preview.json 里 A 案 crest 应与[获认可的提示词](.dsh/skills/tweezer-design/assets/cases/kanagawa/approved.txt)正文一致。其余指令是待验证的设计假设。固定基准只用于测试，勿将画风强加给其他主题。

| 信号 | 处理 |
|---|---|
| BLOCKED_TOOL | 根据错误找路径、安装缺失项或请用户安装。禁止换工具绘图 |
| NEED_REPLAY | 在项目根重跑 qualify |
| RENDER_DRIFT | 对照版本与 .cache/tweezer/drift.png，保留原基准，不能降阈值蒙混 |
| QUALIFIED | 旧试排复演逐像素相同，图像模型与审美尚未验证 |
| PROMPT_MATCH | 获认可的主浪绘画文本匹配，未发单 |
| PRECHECK | 每案一份，命中是复核提醒。零命中也要阅读提示词 |
| FEEDBACK_RECORDED | 用户意见已单独记录。复审后再决定是否重选和重排 |
| REVIEW_REQUIRED | 实看图片后填写评审，技术风险单列 |
| PLAN_ONLY / PENDING | 只有任务，未实际调用图像工具 |
| REVIEW_ONLY | 整件平面审阅包，尚需看图 |
| AUDIT_MATCH | 按锁定素材在 Inkscape 重新排版，母稿与导出结果通过比较 |

## 用户给出反馈时

仅用于已登记的 v0.6 至 v0.8 真实概念。J、A 和反馈原意替换为实际值，绝不把示例意见当成用户反馈。keep、revise、reject 表示明确保留、退修或淘汰。任何追加都会让已选评审失效，不能沿用旧试排打包。纯套版意见只改试排。旧任务回放原版本，不得改版本号绕过检查。

```powershell
py -3 "$K/scripts/workflow.py" feedback J A revise --evidence "用户对本图的实际意见"
py -3 "$K/scripts/workflow.py" review J A
```

## 换自己的模型

先在 DSH 配好模型和授权。让 DSH 查看工具说明，填写本批 brief.json 的 profile。缺少真实标识或不确定能否输出透明 PNG 时可先编译方案，禁止直接批量付费。每个请求锁定提示词、允许的参考和输出名，登记模型实际回执及图像哈希。要求透明素材时，模型若只给白底，整件流程会停止，需要独立解决透明交付能力。

新主题先只选一个方向校准。定稿后保存原始返回和整个 jobs 批次，重排同稿无需再次生图。仓库没有接入用户本机的 DSH 或 Image 2.6，没有验证 Windows 实机。实测环境见 [baseline.json](.dsh/skills/tweezer-design/assets/baseline.json)。换平台可能产生抗锯齿差异，严格模式会报告而不会自动放行。开发回归运行 `python3 -m unittest discover -s tests -v` 和 `python3 tests/check_models.py`，仅用离线测试数据。

## 交付检查

操作前可用 `git diff --exit-code v0.8.0 -- AGENTS.md .dsh/skills/tweezer-design` 检查跟踪文件差异，另用 `git status --short` 检查额外文件。担心 DSH 自行修改程序时，在可信的新克隆中用下面的命令检查原批次与交付目录，F、OUT 换成实际绝对路径。必须保留试排 F，登记任务另保留完整 J，先完成该克隆的 qualify。

```powershell
py -3 "$K/scripts/workflow.py" verify OUT
py -3 "$K/scripts/finish.py" audit F OUT
```

脚本能拒收流程不符的交付，无法拦截宿主在流程外使用任意工具，也无法独立证明模型回执的真实性。若要系统级限制，需由 DSH 宿主另设工具权限。项目没有改动全局权限。当前只输出二维整件平面审阅包，不生成摄影光效或工厂专色版。工艺目标文件只指示位置。

## 从旧项目升级与保存

在旧克隆根目录，确认工作区干净，先用 `git remote -v` 确认远端。下方假设新 bundle 与旧项目目录同级。

```powershell
git status --short
git fetch ..\tweezer-studio-v0.8.0.bundle tag v0.8.0
git merge --ff-only v0.8.0
```

若已各自提交导致不能快进，保留原分支，用 `git switch -c upgrade/0.8 v0.8.0` 单独查看新版。切勿强制覆盖本地改动。离线克隆的 origin 为本地文件，请自行将仓库地址配置成自己的私有远端。模板与示例已在历史里，公开前核对授权。

- template-v1 固定 WebP 与基础测量。v0.1.0 为花枝试排。v0.2.0 增加整件流程、软件检查与审计。v0.3.0 新增艺术方向探索、提示词回归和审美评审。v0.4.0 加入透明原画试排、比色与取舍。v0.5.0 加入整件预演、可见范围检测、重排和渐变。v0.6.0 加入转译方式、发单前误读检查、分阶段退稿与用户反馈复核。v0.7.0 加入尖部衔接、尾标留位、整件和各层共享画法、去主层对照、两次整体复核。v0.8.0 增加缩图主次预判、概念与试排双重复核以及同题前后对照。旧 examples 仅作回归。
- 设计变化用独立分支，每次记录一个变量、盲评理由与打样反馈。jobs、.cache、私有参考和本地密钥默认忽略。重要批次另行备份，只有获准保留的内容才进版本库。
