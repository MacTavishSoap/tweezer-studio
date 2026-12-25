# 审美评审与技术验收分开

v0.8 概念 record 后先看 reviews/案号.small.png，按[缩图判断](unity.md)记录第一眼，再打开该次真实返回，以同样尺寸和背景查看，先隐去候选编号、模型名和成本。没有盲评条件时如实记录。先看是否愿意保留一处具体设计，再填 plans/版本/reviews/案号.json。无法看图就保留空表。评分是人的判断或具备视觉能力的评审模型的记录，脚本不能替代观看。

- viewer 写实际评审者，looked_at_image 在实际看图后填 true。保留请求及图片指纹。
- scores 各项 0 至 5 整数。0 表示缺失，3 表示可用但常见，5 需要能指出本稿独有的优势。expression 艺术表现 25%，finish 绘制精致度 20%，identity 主题辨识与原创转译 15%，color 色彩层次 15%，appeal 商品吸引力 15%，space 空间节奏 10%。吸引力是判断，不等于有销量证据。
- evidence.first_read 写第一眼的位置与视线方向，close_up 写一处笔触、边缘或颜色交界，specificity 写去掉题名后仍能识别的关系，weakness 写最弱处。next_change 给最小改动，保留版也写下一项核实内容。
- decision 为 accept、revise、reject。允许三案全部退回。不得因一组里排名第一就强行通过。主题核心关系丢失、看不到目标画法、照搬具体图形时退回。分数只供比较，不替代选择权。
- engineering_notes 单列图像实际尺寸、白边、分层难度和打样风险。这些不计审美分。另行通过生产检查，不能因艺术分高而豁免工具或供应商校样。


## v0.6 先判定，再排名

查看 reviews/案号.json 中只读的 layout_reference。以镊尖为 0%、圆尾为 100%，排除图片背景。window_pct 是实际模板试排区的长轴范围，boxes_pct 是本案各画框的计划起止。直镊可用段约从 41.5% 起，例如概念若在 23% 处已有关键纹样，要说明如何移入且保留疏密。它们不等于实际显色或厂家许可，仍需看局部柄宽。不要在未知比例的照片上假装精确测量。

在 reviews/案号.json 的 perception 填下列字段。整件试排另填 choice.json 的 review.perception，后者省去最后两项，必须根据真实模板上的新结果重新观察。

| 字段 | 记录方式 |
|---|---|
| reads_as | 隐去题名后最先看成什么，先照实写，勿事后改成意图 |
| match | aligned、misread 或 unclear。抽象稿核验动作和关系，无需猜中原作名 |
| substitute | 同类常见替代款或去掉关键关系的反事实版本，区分实看和假设 |
| reason_to_choose | 与替代款相比，明确哪处位置、空白、色量或接续使它值得选，缺失也要写明 |
| appeal | candidate、weak 或 uncertain。candidate 只是值得展示给用户 |
| template | plausible、reflow 或 infeasible。需要调整位置可以 reflow，失去关键关系则 infeasible |
| template_evidence | 实际 window 与概念显色起止位置的比较、转移方案及风险。只估测时注明 |

运行 `python K/scripts/workflow.py review J A`。reviewer_decision 保留原判，decision 是可执行结果。主体误读或不明确、选购理由弱或未定、无法套版、identity 或 appeal 评分为 0 或 1 都阻止 accept。脚本也核对 reads_as 是否包含预判的误读词，reads_as 仅写第一眼读法，对比与否定说明另写在 evidence。它无法理解自由文本，必须如实标注 match。看不到图就停在待审，不得编造观察。

只有用户明确评价该图时才运行 `python K/scripts/workflow.py feedback J A revise --evidence "实际反馈摘要"`。按实际情况选 keep、revise、reject。新反馈追加到本地 reviews/A.feedback.jsonl，绑定该案图片和指令，保留历次记录，以最新意见为准。未收到意见为 unknown。「还可以」若仅回答画风问题，仅保留方向，按原意记录范围。不得推断定稿或购买意愿。keep 不能越过其他检查，也不等于允许发单。退修或淘汰阻断选择、后续分层与原批次打包。任何新增反馈后都须重审，已入选的重新 select 和 compare。仅对最终布局不满时，原画仍获认可就只退回 choice 和试排，不应误伤原画。

先看整件，再看近处细节。候选用相同轮廓、大小和照明匿名并排。分栏记录审美、消费者偏好和生产结果。不能看图时不写已复核。

| 查什么 | 失败迹象 | 最小改动 |
|---|---|---|
| 母题 | 遮住标题后只剩一堆名词 | 用一条线或一次折面动作连成主体 |
| 色量 | 辅助色与主花争第一眼 | 降低一处对比，保留原版 |
| 结构 | 只有换色，剪影与节奏相同 | 改变间隔和连接方式 |
| 局部 | 每片叶子像不同笔刷画的 | 固定概念图，只重画问题单元 |
| 相似度 | 仍可与原图逐枝对应 | 改视角、对象或叙事 |
| 功能 | 折尖或握持时主花被遮 | 退回画框，勿篡改模板 |
| 印刷 | 缝闭合，线断，胶反光遮字 | 结合供应商参数打样 |

**技术报告**。REVIEW_ONLY 可供人审图，CHECK_MANUALLY 缺可选检测，CLIPPED 可能裁切。mask_diff.exact_changes 为有无剪裁时的不同像素数，alpha_over_1pct 对透明度使用 1% 容差，忽略极淡边缘。只检测当前输出分辨率。仍须人工查看透明余边、相互遮挡和细线。production_ready=false。

**盲评**。先写比较条件，回答 A、B、难区分或都退回。附一处定位证据和一项改动。交换左右再看一次，有矛盾则交给人。优先人工复查高分歧及依赖工艺的设计，同时抽查淘汰样本。用人机一致率和误淘汰率验证后才开放自动淘汰。

跨案研究需要时另按下例写入 J/observations.jsonl，不替代上面的 feedback 命令。单次意见不写入通用规则。

```json
{"series":"demo","model":"dolphin","revision":"example","comparison":["A","B"],"decision":"undecided","evidence":"细茎在整件视图下变弱","change":"先减少花内排线","source":"visual_hypothesis","physical_proof":null,"supplier_confirmed":false}
```

实物反馈另记同款同图的平印与滴胶样品编号、照明角度、供应商、批次和照片。指出哪些细节消失、哪些被胶面增强。无实物时只写假设。
