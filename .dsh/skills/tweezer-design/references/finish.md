# 从透明原画到整件设计

拿到独立透明 PNG 就从这里继续。先读 [软件预检](tools.md)。确定能看到原画，确认它是已获准使用的独立作品，检查有没有白框、签名、概念板文字、破碎边缘或整把产品。程序检查透明通道和可见范围，无法代替这次实看。仅有获认可的提示词或截图时不能伪造原画，不自动重绘。

先按[起笔与留标](composition.md#镊尖接势与镊尾留标)检查空间。外部原画示例给圆尾保留 10% 的连续底色，可按要求调整。旧批次原样复演时不追加参数。

## 1　先试主图，再决定是否添东西

固定原画，记录第一眼识别点、最容易消失的细节和必须露出的底色区域。首轮只用一张主图或一条主纹样。预判高度由局部柄宽控制，先保主体轮廓，再考虑覆盖长度。整件色彩和重心已经成立就停。

从项目根运行，K 代表入口目录。Windows 用 py -3。J 为原生成批次，F 为新的试排目录，OUT 为新交付目录。每次只执行符合输入的一条 compare 命令。

```sh
python K/scripts/finish.py compare F --tail-clear-pct 10 --main wave.png --theme "神奈川" --colors "#F2E6CD" "#A9BFBE" "#172B40"
python K/scripts/finish.py compare F --tail-clear-pct 10 --pattern motif.png
python K/scripts/finish.py compare F --from-job J --use crest
python K/scripts/finish.py compare F --tail-clear-pct 10 --layout arrangement.json --model dolphin
```

- 外部原画入口 --main、--pattern、--accent 各接受一个文件。至少有主图或纹样。不指定款型时同一原画依次试直镊、海豚夹、金羽镊，每款三色。先看终端输出的顺序，对照 F/comparison.png。图层按主图、花纹、点缀依次置入。超过三个素材、要把纹样压到后面或改接头时用自定布局。
- 登记入口 --from-job 保留原批次款型、坐标及已选艺术方向，检查选择、回执和原画指纹。--use 后列保留的 ID，未列的无需再画，省略参数则需要全部登记完毕。若比较其他款，用已登记独立 PNG 做外部试排，另存原批次追踪信息，不能伪称为原批次原方案。
- 调位置时在新 F 用 --model straight --box 650 367 320 40 --turn 0，画框只改第一件，旋转可选 0、90、180、270。程序量取可见像素再等比缩放。极端长幅若缩成一根线，首选重选局部重心或换单元，禁止横拉、压扁和用蒙版截断主体。
- 多层另建 arrangement.json，和 PNG 同目录，按从下到上排列。示意只解释坐标，替换成实际素材与实看后的位置。id 用小写英文开头，可含数字和连字符。box 为原始整张模板的左、上、宽、高。实际约束见 [模板](../assets/templates/models.json)。

```json
{"theme":"双枝","layers":[
  {"id":"stem","file":"stem.png","role":"secondary","box":[726,533,128,20],"turn":0},
  {"id":"bloom","file":"bloom.png","role":"graphic","box":[839,531,84,43],"turn":90}
]}
```

## 2　看整件做选择

v0.8 先看 comparison.small.png，按行对回所选款型和底色，再实看原大图。旧 v0.7 沿用原表。两版的试排必须另填 [review.unity](unity.md)。比较多层时实看 without-main.png。登记任务沿用简报尾色，自动匹配建议底色那一行，手动指定 --tails 覆盖。

| 观察 | 优先试 | 淘汰理由 |
|---|---|---|
| 右端能承一个大形，向左渐弱 | 直镊，主体靠圆尾，长段收细 | 主体压进锥段，末端像贴标 |
| 有两个呼应点或连贯的长枝 | 海豚夹，弧嘴后起笔，长柄分两簇 | 内容越过弯嘴或沿柄等距排队 |
| 主体鼓起，尾部变成小形 | 金羽镊，中部宽腹托住转折 | 大形放到变窄的圆尾后细节消失 |

三色先锁定相同图层、同一大小。默认从主图可见色取色，提出暖中性浅底、同色系浅底和深底。可用 --colors 指定三种不同色号。fit.json 的 similar_lightness_pct 仅粗估主图近亮度比例，无法判断枝梗、浪花边缘、色相或美感。按“主轮廓是否读得出 → 最细接头是否还在 → 留白是否与画面同属一个系列”筛选。都失败就换一组三色或调整布局，勿勉强评第一。色号仅供屏幕试色。

| 设计项 | 开启条件 | 省略或合并条件 |
|---|---|---|
| 底色 | 整件必须决定底色，按模板覆盖可见柄面 | 裸材以近似色并标注假设。渐变、珠光需另做专业验证 |
| 图案 | 需要一个辨识焦点时用 graphic | 纯纹样已成主体可以省略。无明确品牌需求不临时加 logo |
| 花纹 | 留白失去流向且需要重复节奏时单列 pattern | 花瓣排线、浪内刻线已足够时标为内含 |
| 点缀 | 小形能引导视线回到主体时单列 accent | 遮住负形、抢重心、仅为填空就删。连接枝叶用 secondary |
| 工艺 | 默认 flat。需要强调某个可独立移动的对象才提 spot-review | 无独立目标不做局部版。不要用整朵花的位置稿代表花蕊烫金 |

第二轮只改一个变量。若主图已完整，记录为什么不用辅层。若怀疑需要点缀，比较同底同款的有、无两版，指出增加它具体改善了什么。用户明确要独立多素材时按实际对象分开交付，不能用一张合成图复制几份。现有素材合成后无法分拆则明确缺口。

仅神奈川示例可先看浪爪之间的露底、泡沫白边和最深蓝的交界。用宽处承接卷浪，退潮线朝窄处消失。已有刻线就不叠青海波，已有飞沫就不补星点。深底若吞掉外轮廓就淘汰，浅底若吃掉白沫则试中间色。富士山和小舟只在确实产生远近关系时加。未见原画前不宣告某款胜出。

## 3　记录和交接

打包前先完成下方第 4 节的可见范围检查及 review。

DSH 自行看图并在 F/choice.json 填 model、base、why_model、why_base、graphic、pattern、accent、craft、targets、why_craft、observed。款式填英文 ID，底色照抄大写色号。叙述字段写位置与原因，没用也明确写理由。observed 至少含一处缩小后仍能识别的特征和一处风险。缺视觉能力时只交比较图供用户选择。禁止改动 plan 和 comparison 的指纹。flat 对应空数组，spot-review 列出目标 ID。每次改稿另存。

```sh
python K/scripts/finish.py pack F OUT
python K/scripts/workflow.py verify OUT
python K/scripts/finish.py audit F OUT
```

用 Inkscape 复开 master.svg 并查看 whole.png、detail.png 和 plates。核对连接处是否断线、露出方头、压过叶脉，故意断开处能否读成两簇。放大图看接头，整件图判断重心，不能按屏幕像素宣称实际尺寸。任何问题回到 compare 调框，不重抽原画。程序比较裁切前后的透明度、对位画布及复排像素。AUDIT_MATCH 仅说明可复排。交付 [文件表](production.md) 中的整件、分层、工艺记录和清单，另含试排比较、选择依据及局部图。登记入口的评审摘要在 fit.json，外部原画没有模型回执。保留 F 与原 J。只有像素模板时一律标审阅稿。

## 4　可见范围与重排

先读 [整件检查](whole-object.md)。先用原始布局，再用相同原画比对重排，最后选底色。示例命令各用新目录。--reflow right 表示主形靠右，left 表示主形靠左，均不翻转或重绘。支持一个主形、一层可选的 pattern 延伸和一个可选配角。程序只排相邻画框，必须看实际的接头。多支交错用 --layout。

```sh
python K/scripts/finish.py compare F1 --tail-clear-pct 10 --main wave.png --accent boat.png --model straight
python K/scripts/finish.py compare F2 --tail-clear-pct 10 --main wave.png --accent boat.png --model straight --reflow right
python K/scripts/finish.py compare F3 --tail-clear-pct 10 --main wave.png --pattern current.png --accent boat.png --model straight --reflow right
python K/scripts/finish.py compare F4 --from-job J --reflow right --colors "#F2E6CD" "#A9BFBE" "#172B40" --tails "#F2E6CD" "#D9E2E6" "#314864"
```

--colors 指定左端三色，--tails 对应右端三色。相同则纯色。手柄渐变保留在可编辑底色中。登记输入未手动指定时纳入原提案底色。--reflow 会明确取代原来画框，保留素材指纹。自定义 --box、--layout 不与自动重排混用。旧版任务先按原版 audit，重新交付时从 compare 开新试排。

**每轮都看 visibility.json**。程序在每个试排窗口内比较同一款空柄与合成后的原比例画面，排除底色和阴影。单个 RGB 通道相差至少 24 计入显色，至少 55 计入强显色。每列有两点显色才算有效。间隔不超过四列合组，忽略少于四个有效列的组。active_pct 是有效列合计除以试排区长度，不把两印记之间的空白算进去。gap_px 是最大组间空隙。打包时对实际 whole.png 再测，写入 whole-check.json。

- TOO_SMALL 表示有效列低于 34%。先检查 fit_px 和 aspect，短图受高度限制时继续加宽画框没有用。
- DISCONNECTED 表示内空超过试排区的 18%，且超过最长组的 65%。优先移动或移除配角，保留自然停顿。
- FAINT 表示显色面积低于 2.5% 或强显色低于 0.4%。先换底色或核实原画透明度。数值是屏幕筛查起点，不能当作审美得分或实际印刷要求。

v0.6 还须按 [审图](review.md) 填独立的 review.perception，按真实试排判断。若使用 --from-job，pack 将复查入选案反馈、审核与素材。保留 F/source-job.local.json 本地指针，勿对外分享。迁移目录后可用 `python K/scripts/finish.py pack F OUT --from-job J`。若反馈改变，先重审再选配。audit 仅重放历史，不授予当前资格。

在 choice.json 的 review 里写 viewer、first_read、connection、material、accent_decision 和 decision。分别记录实际评审者、缩小时的第一眼、视觉接续、材质由何产生、是否要额外点缀及理由、accept / revise / reject。确认实看且选择 accept 才能打包。全部退回时给出最小改动，停止付费请求。预警触发 RECOMPOSE 时换新目录重排，最多尝试两轮离线修正再总结限制。不得把表现最好的失败候选充作定稿。

只有用户看过本轮具体版面并明确要求保留刻意小标或大留白，才可在 exception 写对象。board 复制本轮 comparison 摘要，model 和 base 匹配选中项，approval 引用该次真实确认，reason 说明构图意图。不能代替用户批准，程序仅验证记录与版面匹配，空图不可豁免。其他情况保留 null。

仅诊断已知方向、原像素比例、纯底平面稿可用 visibility.py。--origin 是裁图左上角在原 1106 × 1080 模板内的坐标。不得用于实拍、渐变、未知缩放或未经对齐的图。
