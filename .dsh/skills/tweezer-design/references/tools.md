# 工具预检、安装和复现

唯一真实排版链为 Inkscape CLI 与桌面同一 SVG 文件，ImageMagick 7 只测量与比较。实测 Debian 13、Python 3.12.16、Inkscape 1.4 (e7c3feb100, 2024-10-09)、ImageMagick 7.1.1-43 Q16。版本号详见 [基线](../assets/baseline.json)。运行要求 Python 3.10+ 标准库、Inkscape 1.4 及以上 1.x、ImageMagick 7.x。程序版本合格还需通过离线样张检查。

## 每次开始

在项目根使用同一个终端。下文以 Windows PowerShell 为例，独立安装时把 $K 换成入口所在目录。macOS、Linux 用 python3 代替 py -3。不要把 Python 库当作桌面软件安装。

```powershell
$K = ".dsh/skills/tweezer-design"
$env:PYTHONUTF8 = "1"
py -3 --version
py -3 "$K/scripts/preflight.py" doctor
py -3 "$K/scripts/preflight.py" status
```

- 没有 py 时尝试 python --version，确保至少 3.10。Python 缺失且已获安装授权时可用 `winget install --id Python.Python.3.12 --exact --source winget`，否则请用户安装 [Python](https://www.python.org/downloads/)。Python 解释器缺失时不能运行自检脚本。
- TOOLS_FOUND 表示找到了软件。NEED_REPLAY 或初次运行需执行 `py -3 "$K/scripts/preflight.py" qualify`。QUALIFIED 才能进入图像任务。复检仅在临时目录重放内置三款，检查透明范围、裁切和复开，按像素对照 three-models.png，临时文件自动清除。旧样只校验机器，并非审美范本。
- BLOCKED_TOOL 给出所有阻断项。BAD_PATH 先纠正路径，BROKEN 检查能否启动，VERSION_MISMATCH 报告真实版本，禁止擅自卸载或降级。MISSING 确认是否装在别处，优先恢复路径。仅在已有本机安装授权时执行 `py -3 "$K/scripts/preflight.py" install-missing`。它只尝试缺失的工具，使用系统包管理器，不自行提权，不自动同意许可。失败时报告退出码和对应的一条安装命令。安装后重新打开终端，重复 doctor 和 qualify，恢复原任务。
- RENDER_DRIFT 查看 .cache/tweezer/drift.png 与基准，记录差异像素。不同平台抗锯齿、色彩管理与 CLI 版本都可能影响结果。严格模式不自动降低阈值。必要时在实测环境复核，再单独评审新平台基线，不覆盖原件。工具、脚本和资源指纹改变须重新 qualify。

## 如何安装

仅针对缺失项执行。Windows 可先用 winget show 核对包 ID。macOS 需已有 Homebrew。Debian 系若包版本太低，停止并给官方安装页，不要换用 convert、在线服务或不明下载源。

| 系统 | Inkscape | ImageMagick |
|---|---|---|
| Windows | `winget install --id Inkscape.Inkscape --exact --source winget` | `winget install --id ImageMagick.ImageMagick --exact --source winget` |
| macOS | `brew install --cask inkscape` | `brew install imagemagick` |
| Debian / Ubuntu 有安装权限的终端 | `apt-get install inkscape` | `apt-get install imagemagick` |

[Inkscape 官方下载](https://inkscape.org/release/) · [ImageMagick 官方下载](https://imagemagick.org/script/download.php) · [WinGet](https://learn.microsoft.com/windows/package-manager/winget/install) · [Homebrew Inkscape](https://formulae.brew.sh/cask/inkscape) · [Homebrew ImageMagick](https://formulae.brew.sh/formula/imagemagick)

Windows 优先 inkscape.com 以获得 CLI 输出。路径可含空格。若已安装但找不到，请先定位文件，再给当前终端指定真实绝对路径。MAGICK_BIN 同理，指定 magick.exe。

```powershell
Get-Command inkscape.com, magick.exe -ErrorAction SilentlyContinue
$env:INKSCAPE_BIN = "C:\Program Files\Inkscape\bin\inkscape.com"
Get-ChildItem "C:\Program Files\ImageMagick*\magick.exe"
```

## 排版经验

1. 锁定底图。原始 WebP 与无损置入副本由 SHA-256 校验。母稿必须保留原点、1106 × 1080 像素和原始长宽比。底色引用 [已有内侧轮廓](../assets/templates/surfaces.json)，图案用更小的安全窗口，两者不能混用。尖端留白仅是假设。
2. 处理透明留边。用 `magick ART.png -alpha extract -threshold 8% -format "%w %h %@" info:` 量可见边界。按有效框等比缩放，旋转 90 或 270 度先交换宽高。看不清主体先检查原画比例，不拉伸。窄幅优先拆成主形和接续单元。模型把一朵花画在很长的空画布上时，不能按整张图片居中。
3. 实际渲染。固定脚本把素材作为独立 image 对象嵌入 Inkscape 图层，绑定已登记位置及剪裁。Inkscape 以 `inkscape master.svg --query-all` 复开查 ID。以 `inkscape master.svg --export-area-page --export-dpi=96 --export-id=td-ground --export-id-only --export-filename=base.png` 单层导出。导出整件时按选定款外接框向四边扩 12 px。96 dpi 用于像素映射，不代表印刷精度。
4. 查裁切。用 Inkscape 分别导出临时有、无剪裁图，再以 `magick compare -channel A -metric AE -fuzz 1% raw.png masked.png null:` 检查变化。超限退回构图。肉眼再看相邻对象是否脱节、细线是否消失、深浅底是否有白边。
5. 精调时在 Inkscape 打开 master.svg，保留原版，另存修订。打开“图层和对象”，锁定背景、单独切换底色和主辅层。需要移动时回填 brief 的 box 和 turn，再按版本复核。位图只能整体移动和替换。不要用自动描摹假装获得可编辑原画。手改母稿后清单失效，交接前重新核对全部对位导出。
6. 工艺位置文件只标记目标对象。平印不加假金属光。滴胶、烫金等须在专业软件中由设计人员独立制版，等待供应商参数。未验证 OpenDesign 保留 Inkscape 图层、剪裁与尺寸前，不用它替代本流程。

## 失败报告示例

“缺 Inkscape。原画已保留在本批次 art。当前没有安装权限，请在 Windows 运行上表的 Inkscape 命令。装好后我会复检再从 pack 继续，不重新生图。” 已经过的步骤不要重复付费。
