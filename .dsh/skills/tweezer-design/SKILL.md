---
name: tweezer-design
description: 为造景贴纸用的直镊、海豚夹、金羽镊做二维整件表面设计。接收已生成的独立透明 PNG，试款、比底色、决定五项取舍并复排。处理文字主题、风格图、艺术方向探索、独立绘画提示词、构图、审美评审、工具诊断、Inkscape 分层交付和复现。支持风格抽象、连续纹样、主体误读预审、缩图层次与亮度失衡诊断、购买意愿反馈和退稿。适合复盘图案过度简化、图层串入其他主体或同一模型换提示词后效果不同的问题。
---

# 造景镊子设计

将本入口目录记为 K，当前工作项目根记为 P。在 P 运行命令，用 K 的实际路径定位脚本，工作文件只进 P/jobs/新批次和 P/.cache/tweezer。设计期间只读 K。仅开发、回归、评审、写提示词、用户叫停时绝不发起图像请求、试调用或付费重试。用户已认可的原画或提示词先原样保留。若只要一个环节，交付该环节即可。

## 1　工具与边界

先读 [工具手册](references/tools.md)，核对 Python，运行 preflight.py doctor 和 status。缺工具先找路径，有安装授权才用 install-missing，否则明确需要用户安装的工具和命令。首次或变更时跑 qualify。校验未通过仍可离线调研、规划和编译，禁止发单或把预览当成品。DSH 负责规划，用户指定图像工具负责画稿，Inkscape 负责置入和导出，ImageMagick 7 负责量取与比较。只运行随包编排程序，不临时写代码绘画、不描参考图、不给缺失软件找替代渲染器。技术检验只验证文件和环境。

**已有原画时直接进入第 5 步。** 用户认可现成画稿时保留原件，跳过重新调研、生图和模拟回执。若只有认可的文字，没有透明原画，明确缺什么，禁止以旧样图冒充。

先读 [整件设计与退稿案例](references/whole-object.md)。判断底色、印刷图案和工艺怎样共同形成产品印象。先设计整件，再拆必要的可移动单元。单独原画通过不等于产品通过。

## 2　由主题决定风格

先读 [艺术指导](references/art-direction.md) 和 [运行手册](references/production.md)。用 workflow.py new 创建任务。先打开用户参考或调研当前主题，记录来源、看到了什么、怎样重新画和舍弃什么。没有证据的地方标为假设。还没有写出本次主题的视觉特征前，不看旧图册或带画风的示例。禁止把旧案例中的色板、题材与简化要求默认为用户偏好。

先读 [风格转译与误读预审](references/translation.md)。先填 art.sources、identity、freedom、routes 并 explore。按 D1/D2/D3 比较艺术方向。再根据用户指示或设计判断选定一个方向，填 selected 与 reason，完成 brief.translation。把最可能的误读和导致它的造型线索留在评审侧。只有题材和风格明确匹配时才按需打开 [图册](references/atlas.md)。已认可的提示词按原文保留为对照。仅用户要求神奈川或回归时使用 benchmark，严禁把这个例子的主体或画风写进其他主题。

## 3　构图与绘画分开

新款先读[整件关系与统一画法](references/unity.md)。从当前主题重推主次、空间和明暗，复用判断方法。勿默认沿用上一稿的元素或底色处理。先说清缩小后要保住哪个形、空隙或节奏，哪一处必须退后。填 unity、各案 structure（含 small_read、quiet）、各层 binding，逐案做删减对照和交界检查。

打开 [原图](assets/templates/original.webp)、[坐标](assets/templates/models.json) 及 [空间对照](references/composition.md)。上到下为直镊 straight、海豚夹 dolphin、金羽镊 golden-feather，左尖右尾。只在指定 window 内规划图案。三款各一批次，共享主题特征。未给款型时按构图预选，已有原画则先试三款。厂模另读 [印前边界](references/templates.md)。

新款默认按[镊尖接势与镊尾留标](references/composition.md#镊尖接势与镊尾留标)安排两端。先定第一笔如何顺着轮廓长出来，保持中段饱满。圆尾预留连续底色，未给标志不要画字或占位框。外部原画也按此复核。

在已选艺术方向下比较 A/B/C 三种空间安排，先规划柄宽、动线与停顿。按底色、花纹、图案、点缀、工艺写明角色。打开 [整件示意](assets/product.jpg) 与 [套版反例](assets/three-models.png)，只核对完成度。写每个独立素材的绘画指令并 plan。逐一审阅 concepts.json 与 layers-preview.json。对照 precheck/案号.json 逐案预测第一眼，风险未消除就改形重做 plan。不要批量签 clear。没有看图能力不得假称已看。未授权则停在计划，说明缺口。

## 4　获准后才发单和评审

核对 DSH 实际工具及模型标识。只为获准的一项执行 ticket。严格按请求文件的 prompt 和 attached 调用，返回真实文件后 record。绝不静默换模型，不把内部案例提交给服务。失败先查原调用。按[整件关系与统一画法](references/unity.md)分别核对概念与实排。先实看本次生成的案号.small.png 和试排时的 comparison.small.png，再看对应原图。缩小后主次消失或配角抢眼都要退修。多层试排打开去主层对照。按 [审图](references/review.md) 实看图片，填 reviews 下的表单，运行 review。填写 perception，分别核对第一眼、值得选它的具体原因和模板适配。以 review 的有效 decision 为准，允许全部退回。明确用户结论用 feedback 单独登记，即使已选也要重审。用户指定选择或明确授权自动选择后，只有 accept 的概念可 select，再逐个处理透明层。不得用分层方便或返回尺寸取代审美评判。

## 5　实际交付

按 [成图选配与交接](references/finish.md) 运行 finish.py compare。先查 visibility.json，主角过小、间隔失衡、显色不足时用同一原画重排。实看每款的三个底色，先评主图，再决定是否需要独立花纹、点缀、配角或局部工艺。五项都要决策，可以省略。把款型和取舍写进 choice.json 并独立重填 review.perception。遇到 RECOMPOSE 不能交付或自行批准例外。执行 finish.py pack、workflow.py verify、finish.py audit。复开 master.svg，实看 whole.png、detail.png 和分层接头。未达标另开试排目录，优先只动位置、底色或素材取舍。交整件、分层母稿、独立透明原画、对位层、工艺意图与清单。内置模板只交二维审阅稿。旧批次见 [兼容说明](references/run.md)。阻断时说明原因、保留路径和恢复命令。
