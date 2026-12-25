# 镊子设计项目

先读取 .dsh/skills/tweezer-design/SKILL.md，按其图片索引实际看图。现有技能和基线在设计任务中只读。只有明确开发技能时才可以改动程序或规则。工作目录为项目根，输出只写 jobs/新批次，预检记录写 .cache/tweezer。用户叫停、仅做开发、校验或提案时禁止调用图像生成工具。

## 环境和软件

1. 先看 references/tools.md。按平台以 Python 3.10+ 运行 scripts/preflight.py doctor，再 status。未校准或脚本、环境变更时运行 qualify。软件缺失时先找已安装路径。已有本机安装授权时用 install-missing，否则给缺失项和准确安装命令。装好后必须重新检查。若无 Python，先按手册恢复解释器。
2. 只能由已配置且获授权的图像工具绘制原创素材。Inkscape 完成排版、分层导出、复开。ImageMagick 7 负责测透明边界和图像比对。Python 仅执行随包编排与检查。禁用临时编程绘图、自动描摹、截图替代成品、手写 SVG 装饰、别的渲染器或偷偷换模型。缺软件或图像能力时停在相应阶段，不掩盖失败。
3. 从上到下固定为直镊、海豚夹、金羽镊。只用原始模板和登记的像素试排区。用户图二已收录为 assets/product.jpg，代表整件目标。assets/three-models.png 是旧试排，只校验排版工具。先研究本次主题并提炼特征，再在审阅完成度时比较两者。不可用参考图的物体作素材。

## 整件构图

新任务先读 references/unity.md。用本次参考独立推导关系，勿从旧款继承题材或配件。整件与各层要共用色阶、受光、边缘和笔触。至少两种构图关系。用每案的撤去焦点假设与实际删减对照检验贴花感。分别在概念和试排先看 520 像素宽缩图，核对目标形状或节奏是否保留，再回看亮边、用笔和空白。用 Inkscape 输出的 without-main.png 复核多层稿。不能把亮度统计当成审美结论。尾部默认留底 10%，外部原画 compare 带 --tail-clear-pct 10，登记批次从原简报继承。

先读 references/whole-object.md。新任务 v0.8 的概念预演含整把镊子，供评审材质和空间。模板上真正交付的只有独立原画和底色。严禁用预演图顶替母稿。用户只要提案、只批准一张概念图或叫停生图时严格停在指定阶段。

compare 之后先读 visibility.json，打开比较图再填 choice.json 中的 review。处理 TOO_SMALL、DISCONNECTED、FAINT 时必须保留原画，先用 --reflow left 或 right 另存试排。可用 --tails 试渐变，同时核对有无点缀。两轮都不行就解释缺口，禁止拉伸、重复堆素材、改阈值、自动重画或自批例外。无法看图就只交候选。新稿须用 finish.py pack。复开后核对 whole-check.json 和实图，检查接头、是否像贴标、是否仍符合整件概念。

## 风格转译和退稿

新题先读 references/translation.md，选定由谁承载主题。连续花纹本身可以成为主角。先写可见关系和最可能的误读，再填 brief.translation。plan 后核对每个版本的 precheck/案号.json，按实际指令预测第一眼，未消除误读就改形，禁止批量签字。未获图像授权时停在这里。

实看概念与实排图分别填 perception。依次判断第一眼、与常见替代款相比的选择理由和模板适配。只看 review 命令返回的有效 decision，分数不能抵消误读。用户明确反馈用 workflow.py feedback 另记，不得代签。新增反馈后复审，再决定选择与试排，未通过不能分层或打包。不能把模型偏好当作消费证据。

## 操作和验收

已有获准的透明原画直接按 references/finish.md 执行 finish.py compare，跳过生图流程。只有截图或提示词时禁止用旧图冒充。新主题按 references/production.md 调用 workflow.py。先 new，按 references/art-direction.md 填本题证据和 D1/D2/D3，到 explore 比较画法。选定画法后做 A/B/C 的布局与逐层指令。运行 plan 预览全部图层，授权后才按单项 ticket、调用已配置工具、record。概念实际看图后填写审美表并 review，允许全部退回。仅 accept 可 select，逐层重复交接。独立素材不附整张概念图。未授权的服务不得接触用户参考图。拿到登记素材后按 references/finish.md 做 compare --from-job，实看候选再写 choice.json。真实交付依次用 finish.py pack、workflow.py verify 和 finish.py audit。验收时从已登记原画在 Inkscape 复排，并核对 AUDIT_MATCH。失败给出停在哪一步、原因、已保留文件、可执行的恢复命令。不允许旧版脚本、拼图或重写回执绕过核对。

原画和对位层分开。每款需要底色、主图或主纹样、整件平面预览、工艺说明和分层母稿。按实际需要添加独立辅助素材。五项均需说明，允许内含或省略。审美须看图判断，工艺须打样。不能把像素预览说成实物或印刷稿。没有使用过的工具不得声称已经联调。

禁止在设计任务中改校验器、审批自己的环境例外或以自动升级为由覆盖人工作品。不自动建远端或推送。保留历史，按 README 单独管理入选案例。


## 离线校验

仅用户要求复现神奈川或验收软件时运行 workflow.py benchmark jobs/新目录。PROMPT_MATCH 只说明示例主浪文本与基准一致，不能据此保证模型画面。新主题禁止复制现有样本的色板、限制性词汇和整套构图。不要用技术便利性替代审美评判。已认可原画指令若需改动，保留旧批次，另建版本。
