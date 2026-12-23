# 造景贴纸镊子设计工作室 · v0.2.0

DSH 项目版。内含直镊、海豚夹、金羽镊三款固定底图、图例、完整 brief 样本、工具安装指引、离线套版基准和交付核对程序。默认不发起任何图像请求。

## 第一次运行

新目录中执行下列命令。已有本地项目时见后文的升级方式。

```powershell
git clone .\tweezer-studio-v0.2.0.bundle tweezer-studio
cd tweezer-studio
dsh
```

**先把这段发给 DSH**

> 在项目根读取 AGENTS.md 和 .dsh/skills/tweezer-design/SKILL.md。仅做离线验收，禁止生图。按 tools.md 自检 Python、Inkscape 和 ImageMagick。缺工具先查路径，已授权安装才安装，否则给出具体命令。运行 qualify，报告实际版本和像素差异。对照整件目标和旧试排解释差异。用 complete.json 验证 plan。只查看已配置图像工具的能力说明，告诉我真实的模型标识、是否可传图、是否能返回透明 PNG。没有证据写未知，不发测试请求。

DSH 未自动发现时让它按上述路径读取。项目目录只包含规则、资产和本地程序。账号、DSH 与生图模型由本机提供。没有附带令牌、默认计费入口或臆测的 API 地址。

**正式主题任务示例**

> 用项目流程为海豚夹设计「初夏青梅」。把参考图的弧线转为果实受力方向，重新组织主果、枝条与露底。给我三种空间方案和完整生图任务。先停在 plan，我选定后才准向我配置的 Image 2.6 发单。最终按整件平面图、分层母稿、独立原画、对位层和工艺意图交付，报告 audit 结果。

## 两张图片分工不同

| 视觉目标 | 工具基准 |
|---|---|
| ![整件设计目标](.dsh/skills/tweezer-design/assets/product.jpg) | ![旧版试排](.dsh/skills/tweezer-design/assets/three-models.png) |
| 从柄面底色、局部尺度、留白和材质关系判断完整性。图中产品轮廓不能替代你的三款底图。 | 只验证工具能否复现固定素材的旧排版。单层花纹不能通过完整交付。 |

[完整任务样本](.dsh/skills/tweezer-design/assets/demo/complete.json) · [看图转译](.dsh/skills/tweezer-design/references/atlas.md) · [空间规划](.dsh/skills/tweezer-design/references/composition.md) · [软件安装与操作经验](.dsh/skills/tweezer-design/references/tools.md) · [生产步骤](.dsh/skills/tweezer-design/references/production.md) · [打样边界](.dsh/skills/tweezer-design/references/templates.md)

## 离线验收

以下 Windows PowerShell 示例也可交给 DSH 执行。macOS 或 Linux 用 python3，复制文件用 cp。只在缺工具且允许安装时运行 install-missing。新终端重新定义变量。换一个新目录可保留旧工作。

```powershell
$env:PYTHONUTF8 = "1"
$K = ".dsh/skills/tweezer-design"
py -3 "$K/scripts/preflight.py" doctor
py -3 "$K/scripts/preflight.py" qualify
py -3 "$K/scripts/preflight.py" status
py -3 "$K/scripts/workflow.py" new jobs/offline-01 --model golden-feather --theme "退潮露礁"
Copy-Item "$K/assets/demo/complete.json" jobs/offline-01/brief.json
py -3 "$K/scripts/workflow.py" plan jobs/offline-01
```

| 信号 | 处理 |
|---|---|
| BLOCKED_TOOL | 根据错误找路径、安装缺失项或请用户安装。禁止换工具绘图 |
| NEED_REPLAY | 在项目根重跑 qualify |
| RENDER_DRIFT | 对照版本与 .cache/tweezer/drift.png，保留原基准，不能降阈值蒙混 |
| QUALIFIED | 旧试排复演逐像素相同，图像模型与审美尚未验证 |
| PLAN_ONLY / PENDING | 只有任务，未实际调用图像工具 |
| REVIEW_ONLY | 整件平面审阅包，尚需看图 |
| AUDIT_MATCH | 按锁定素材在 Inkscape 重新排版，母稿与导出结果通过比较 |

## 换自己的模型

先在 DSH 配好模型和授权。让 DSH 查看工具说明，填写本批 brief.json 的 profile。缺少真实标识或不确定能否输出透明 PNG 时可先编译方案，禁止直接批量付费。每个请求锁定提示词、允许的参考和输出名，登记模型实际回执及图像哈希。要求透明素材时，模型若只给白底，整件流程会停止，需要独立解决透明交付能力。

新主题先只选一个方向校准。定稿后保存原始返回和整个 jobs 批次，重排同稿无需再次生图。仓库没有接入用户本机的 DSH 或 Image 2.6，没有验证 Windows 实机。实测环境见 [baseline.json](.dsh/skills/tweezer-design/assets/baseline.json)。换平台可能产生抗锯齿差异，严格模式会报告而不会自动放行。实际测试运行 `python3 tests/test_flow.py` 和 `python3 tests/check_models.py`，仅用离线测试数据。

## 交付检查

操作前可用 `git diff --exit-code v0.2.0 -- AGENTS.md .dsh/skills/tweezer-design` 检查跟踪文件差异，另用 `git status --short` 检查额外文件。担心 DSH 自行修改程序时，在可信的新克隆中用下面的命令检查原批次与交付目录，J、OUT 换成实际绝对路径。必须保留完整 J，先完成该克隆的 qualify。

```powershell
py -3 "$K/scripts/workflow.py" verify OUT
py -3 "$K/scripts/workflow.py" audit J OUT
```

脚本能拒收流程不符的交付，无法拦截宿主在流程外使用任意工具，也无法独立证明模型回执的真实性。若要系统级限制，需由 DSH 宿主另设工具权限。项目没有改动全局权限。当前只输出二维整件平面审阅包，不生成摄影光效或工厂专色版。工艺目标文件只指示位置。

## 从旧项目升级与保存

在旧克隆根目录，确认工作区干净。下方假设新 bundle 与旧项目目录同级。

```powershell
git status --short
git fetch ..\tweezer-studio-v0.2.0.bundle main
git merge --ff-only FETCH_HEAD
git fetch ..\tweezer-studio-v0.2.0.bundle tag v0.2.0
```

若已各自提交导致不能快进，保留原分支，用 `git switch -c upgrade/0.2 FETCH_HEAD` 单独查看新版。切勿强制覆盖本地改动。离线克隆的 origin 为本地文件，请自行将仓库地址配置成自己的私有远端。模板与示例已在历史里，公开前核对授权。

- template-v1 固定 WebP 与基础测量。v0.1.0 为花枝试排。v0.2.0 增加整件流程、软件检查与审计。旧 examples 仅作回归。
- 设计变化用独立分支，每次记录一个变量、盲评理由与打样反馈。jobs、.cache、私有参考和本地密钥默认忽略。重要批次另行备份，只有获准保留的内容才进版本库。
