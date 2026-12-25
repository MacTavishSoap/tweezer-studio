# 从主题到整件审阅包

所有命令从同一项目根运行。以 K 指向本入口目录，J 为新批次，OUT 为新交付目录。Windows 用 py -3，macOS / Linux 用 python3。路径有空格时加引号。[软件预检](tools.md) 是图像阶段的前置条件。各脚本不连接模型，不读取密钥，外部付费请求由当前 DSH 工具按用户授权执行。不要运行示例中的真实调用阶段来测试连接。

## 先看主题，后看模板

先用 [艺术指导](art-direction.md) 收集本题参考。在写出自己的主题识别关系之前，不读取具体作品示例。下方示意只比较整件完成度。下文 K 是入口目录，J 与 OUT 为任务和交付目录，均从同一项目根执行。

v0.8 新任务按[统一画法](unity.md)完成字段和预审。旧任务沿用创建时的记录，不覆盖已认可提示词。benchmark 按 v0.6 原文复演。

## 一　把整件看成一个画面

![完成度基准](../assets/product.jpg)

这张图决定完成度。贯穿的暖色柄面把主花与空白连起来。左款主花靠近局部全宽，细线向柄尖放松。中款通过大花、小花、芽的尺寸差让视线行进。右款中间明显停顿，上下两簇互为呼应。花色、裸金属长度、三个相同直柄、画面光线均不移植到真实模板。

![仅用于验工具](../assets/three-models.png)

这里的单枝本身完整，但放进柄内像局部标记，手柄底色没有设计，主次缺少独立控制。此图只用于离线验证和反例诊断。新作不要通过均匀放大、把点缀撒满或硬塞满窗口来修正。

- 整体先行。先看主体横跨**当地柄宽**的程度，再看沿长轴留下多少完整空段。用能说出的对比描述，如“大面切入一处窄白，下一处留一长段连续底色”。把主形画成适合当地比例的姿态。缺乏重心就重排，避免把一张超长插画整个缩进去。
- 对接先行。图层的 join 说明接续方向、暴露的端点、相互遮挡或故意留缝。需要连成一笔的主体内部不要硬拆。辅助、点缀或底纹按需独立。若整件只需一个 graphic 或 pattern，删除方案中多余层，并在该 variant 的 single_art_reason 写至少六字具体理由。工艺按对象登记。若用户只要单枚图案，明确作为局部试排处理。
- 审图时问“拿掉摄影和高光，整件色块和留白还成立吗”。整件效果图与图案素材需同源，不能让生成模型另画一把形状不同的产品来通过验收。

## 二　规划和校准

1. `python K/scripts/workflow.py new J --model golden-feather --theme "退潮露礁"`。也可加一个或多个 --ref 本地路径。新建后仅读取个人图片，不自动外发。每款一批次。填写 J/brief.json，仅字段不明时查 [纸灯字段样本](../assets/demo/lantern.json)。先填 art.sources、identity、freedom、routes，执行 `python K/scripts/workflow.py explore J`。从 D1/D2/D3 中选择一种艺术方向，写入 selected 与 reason，完成 [translation 转译卡](translation.md)，再填 A/B/C 三个空间方案。主题、证据、设计动作、放弃点必须来自当前任务。不要把海岸色板视为默认。
2. profile 使用 [公开配置字段](../assets/profile.json)。planner 写实际规划模型别名，provider 写当前 DSH 工具别名，renderer 写实配图像模型标识。版本、seed、尺寸或质量未提供填 null。alpha_output 与 image_input 必须查真实工具说明，未知填 null。不得写地址、令牌和授权链接。send_refs 默认 false。只有用户许可、支持图像输入且本批附件均允许发送时才设 true，概念阶段发送已登记参考，v0.3 分层阶段不传参考或整张概念图，以免附带其他对象。用户只授权部分附件时须另建仅含授权图片的任务。
3. surface.color 填预览底色。surface.appearance 填预期材质外观。balance、silhouette、detail、omit 分别写色量、缩小可识别轮廓、保留细节和主动舍弃项。finish 设 flat 时每案 finish_on 为空列表。设 spot-review 时列出需要工艺讨论的图层 id，工艺对象要能单独移动。每案的 layers 由底向上，role 用 graphic 表示主图，其余为 secondary、pattern、accent。id 为小写英文开头的英文数字或连字符。box 是整张底图内的 [左,上,宽,高]，turn 为顺时针 0/90/180/270。禁止把底色伪装成花纹或让模型画定位线。
每层要填与 selected 对应的 direction_id、专属词 exclusive 和独立 illustration 七段。详见 [艺术指导](art-direction.md)。自定义已认可指令时，可将按脚本拼成的完整 prompt 字符串的 UTF-8 SHA-256 存入 locked_sha256。不要把整个 JSON 文件的摘要填进来。文本锁只对原始指令负责，不控制服务端改写。

4. `python K/scripts/workflow.py plan J`。即使缺图像服务也能写出三案。检查 plans/版本号/directions.json、concepts.json、layers-preview.json，预览所有独立绘画指令。专属词按不区分大小写的连续子串检查，不能识别未列出的别名，避免选择过短的通用词。逐案指出主体与空白、工艺位置、最先删除的细节。按转译卡手册实读每案指令并填同目录 precheck/案号.json。未审核不能 ticket。如用户只要计划，至此结束。换规划模型时给相同证据，先比较三案是否真正改变剪影、色量、方向。结构不合格先改 brief，零次生图。
5. 同一主题首次校准须先过 doctor 和 qualify。换图像模型先固定同一份 prompt、输入图、画幅和服务可支持的参数。仅在用户已授权的预算内先测一个方向。未通过则只修最差的一项，记录选择，不自动扩批。同名模型、相同 seed 不保证相同像素。选中后锁定原始 PNG，重排时优先复用。改模型、参数或提示词建新版本。

## 三　一次只处理一个任务

下列 A、pool、trace 来自填写样本。标识须从实际计划读取。若无用户授权、无实际生图工具或缺视觉评审能力，保留已有计划或原画并说明缺口。不得编造回执。

1. `python K/scripts/workflow.py ticket J A`。读取输出的请求 JSON。任何阻断都停止图像阶段。PENDING 仅表示任务已登记。查当前工具真实接口，将 prompt 原样传入，按该接口映射已确认支持的非空参数及 attached。自 v0.5 起概念为一把完整产品的材质与构图预演，分层是单一透明单元。旧任务保留原平面提示词。工具不支持所需参数则暂停，不能静默替换。完整交付需要 alpha_output 为 true，能力不明时连概念发单也会拦下，避免花费后才发现无法分层。保存原始返回到 J 下指定 output。超时或中断先核对工具执行记录。已有票据禁止重复创建，确认未实际提交才可沿用原票据。
2. `python K/scripts/workflow.py record J A --actual "实际图像模型标识"`。可选 --version 实际版本、--seed 返回整数、--revised 路径。改写 prompt 若可见，在项目本地单独保存全文，该参数登记文件哈希。只有真实返回才登记，模型名是 DSH 如实报告的值，不是服务商签名的证明。若输出是无透明通道图片，不得代码抠图。需改用支持透明的已获准工具或请用户在专业软件中另行处理，当前批次不能冒充合格。
3. 先打开 reviews/案号.small.png，再打开概念原图，检查焦点、动线、空白。按 [审图](review.md) 填表后运行 `python K/scripts/workflow.py review J A`。真实用户对本图给出明确意见时单独登记 feedback 并重审。只有有效 decision 为 accept 且用户指定或已授权自动选择时才运行 `python K/scripts/workflow.py select J A --reason "具体可见理由"`。只为选定案执行分层。读 J/selection.json，每个 id 分别重复 ticket、授权范围内的工具调用和 record。禁止一次请求后切参考照片来补层。需要重画时另建批次，保留旧票据。
4. 新作走 [成图选配与交接](finish.md)。执行 `python K/scripts/finish.py compare F --from-job J`，有需要可用 --use 先试主图。按手册完成观察、选配、交付和复排。只有外部透明原画时直接从该手册开始。

### 旧版固定底色复排

仅旧任务保留以下路径。新稿用上面的选配步骤。

1. `python K/scripts/workflow.py pack J OUT`。这一步只用既有资产和专业工具，不再请求生图。选中概念、提示词、实配模型、素材指纹、裁切与环境都要通过。修软件后从此步继续。未通过前不得把 proofs 目录当作交付。复现同稿时保留整个 J 和同一代码版本，换 OUT 即可重排。
2. `python K/scripts/workflow.py verify OUT` 检查交付清单与源素材是否变化。再运行 `python K/scripts/workflow.py audit J OUT`，从已锁原画用 Inkscape 离线重排一次，核对母稿、独立原画及各层像素。保留 AUDIT_MATCH 结果。只核对清单无法发现重写清单的替代稿。文件完整性不代表审美通过，清单也不是数字签名。交付前用实际看图能力检查 whole.png，复开 master.svg，逐层开关核对。留下 [评审记录](review.md)。缺少实物规格时只交审阅稿。

## 四　离线复现获认可的文本

仅针对神奈川回归，执行 `python K/scripts/workflow.py benchmark 新目录`。只需 Python 标准库，建立历史结构的离线案例，未配置可发单的模型。PROMPT_MATCH 表示 A 案 crest 原画提示词匹配参考文本，核对时统一换行并忽略文本文件末尾换行。该命令不调用图像模型、不制作新画稿，也不代表其他五条提示词已经被实际验证。新主题用 new，不要用 benchmark 当默认模板。

## 五　交付和返修

| 文件 | 使用方法 |
|---|---|
| whole.png | 该款整件二维平面预览，含底色与原轮廓。未模拟摄影光效 |
| master.svg | 锁定模板、独立矢量底色、可移动的 PNG 图层，切勿宣称原画已矢量化 |
| art/ | 每个独立原始透明单元，不带产品、工艺或摄影背景 |
| plates/ | 含底色的逐层对位导出，每张 1106 × 1080，按文件名前缀叠放 |
| process/ | 工艺意图及目标对象对应的彩色位置参考。无供应商参数时不得作为专色版 |
| review-summary.json | 记录当前艺术方向、实看评审结论及技术状态。完整评审留在 J |
| layout.json、manifest.json | 位置、色彩、图层、工具版本、模型回执摘要和文件指纹。均无印刷授权 |

按一款一目录交付三款，审图时把三张 whole.png 同比例并排。回执与私有参考默认只留在 jobs。新主题需要重新评审。审批后再把可保留的案例与修改理由加入图册。用户要做产品摄影时单独规划，不混入装饰层。
