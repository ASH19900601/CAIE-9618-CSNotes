# CAIE 9618 AS Computer Science · Paper 1

按 [2027–2029 考纲](Paper1/Originals/syllabus.pdf) 整理的真题、评分标准（MS）和中英双语笔记。完整下载仓库后，打开 [Paper1/index.html](Paper1/index.html) 查第 4–8 单元题库，或直接阅读 [第 4–7 单元 MS 合订本](Paper1/output/pdf/9618_P1_Units4-7_MS.pdf)。请保留目录结构，网页和 PDF 依赖相对路径跳转原卷。

## 给接手的 AI

先读 [当前整理要求](Paper1/整理要求.md)、[完整偏好与历史示例](References/CAIE9618_笔记要求与偏好_完整版%281%29.md) 和 [底稿格式与编辑方法](Paper1/Source/说明.md)。旧文档里有已撤回的做法、其他试卷的要求和当时的待办。按用户最新指定的单元和要求继续。此前用户要求先跳过前三章，由同一助手逐题通读，不使用子代理。

| 进度 | 接手位置 |
|---|---|
| 第 4–7 单元已整理、对照样张、复查灰色备选并核对清单 | [可编辑的 MS 底稿](Paper1/Source/MS) · [分册及合订本](Paper1/output/pdf) · [图片](Paper1/PNG) · [版式核对记录](Paper1/Source/MS/目录说明.html) |
| 第 8 单元已有分类和 35 张笔记卡，尚未按第 4–7 单元的格式制作 MS 分册 | [U8 底稿](Paper1/Source/U8.txt) · [SQL 例题](Paper1/Source/SQL.txt) · [分类题库](Paper1/U8.html) · [按考点归档的材料](work/bytopic) |
| 第 1–3 单元保留已有材料 | [全卷索引](Paper1/Source/9618.tsv) · [U1](Paper1/U1.html) · [U2](Paper1/U2.html) · [U3](Paper1/U3.html) |

**版本选择**　以 `Paper1/Source/MS/Unit4.txt` 至 `Unit7.txt` 为当前 MS 底稿，网页文件名为 `Unit4_MS.html` 等。`U4.txt` 至 `U8.txt` 是分类卡片底稿。`Unit4.html` 和 `work/before_*` 保存旧版，供回查差异。已核对清单的两处非 MS 例子是 4.1-E 处理器类型、7.1-N 海洋污染监测。第 5、6 单元未发现值得从清单补入的缺口。

## 按题核对与取舍

1. 从考纲确认范围，再用 [9618 全卷索引](Paper1/Source/9618.tsv) 找编号、题号、QP 和 MS 页码。主卷收录 2021 年夏季至 2026 年夏季的 33 套，原始 979 条小问，同卷合并后 920 条。2021 年夏、冬两季各自的 11 与 13 卷重复，保留两处来源。第 4–8 单元的 [分章清单](Paper1/Source/分章小问.tsv) 包含 487 道主卷小问和 32 道旧题。
2. 阅读 [9618 原卷](Paper1/Originals/9618) 的完整题干、图表、分数和评分限制。遇到空缺再查 [42 套 9608 旧卷](Paper1/Originals/9608) 和 [旧题选编](Paper1/Source/9608.txt)。另有 [第四单元补题](Paper1/Source/Unit4/补题.txt) 及 [第五单元补题](Paper1/Source/MS/补题5.txt)。关键词只用来定位。箭头、勾选、图形、表格、代码和上下标要看原页。
3. 按给分意思去重。英文保留专业术语，中文讲题意和易错处。相同意思合并出处，独立得分点、情景要求和分值上限保留。主记以外的独立 MS 选项用 `~` 标灰并附来源。计算、追踪、SQL 等用例题说明方法，避免背固定结果。
4. 参照 [第 2、3 单元原样张](References/样张) 的布局和可理解的手写修改。[逐页预览](References/样张/逐页预览) 中 `u2`、`u3`、`ram` 分别对应 Unit 2、Unit 3 的 3.1、RAM/ROM 三份 PDF。
5. [AS 知识点清单 2026](References/AS知识点清单2026) 是用户压缩包内的 12 份 PDF。仅当现行考纲要求、已收录两套考纲真题均未直接考查且没有对应 MS、现有笔记仍有实质缺口时才引用。标清章节、页码和「非 MS」。`&` 生成灰色斜体补充，`>` 生成非 MS 思路框。逐章复查重复内容。

## 查找原卷示例

在 [work/bytopic/8.3.tip](work/bytopic/8.3.tip) 找到编号 867，对应 9618 s21·11 Q7(b)(iii)。在 [work/Q.json](work/Q.json) 用字符串键 `"867"` 查看题卷、页码、题意、给分提示和抽取的 MS 文本。回到 [题卷](Paper1/Originals/9618/s21-11-qp.pdf) 及 [评分标准](Paper1/Originals/9618/s21-11-ms.pdf) 对照原表。

- [work/bytopic](work/bytopic) 中 `.ask` 是题意，`.tip` 是题意加评分提示，`.txt` 带评分文本。第 8 单元按 `8.1a`、`8.1b`、`8.2`、`8.3` 分组。
- [work/text](work/text) 按卷分页，[work/pairs](work/pairs) 配对题卷和 MS，[work/visual](work/visual) 有部分原卷页图。缺图可用下方命令渲染指定页。
- [work/index](work/index) 保存历次逐卷记录，字段见 [记录说明](work/READ.md)。[work/layout.json](work/layout.json) 保存页码和文本定位。新增场次要维护已有小问编号，避免重排导致笔记指向错题。

## 本地使用

阅读成品无需安装依赖。以下命令在仓库根目录执行。原环境为 Python 3.13，依赖版本见 [requirements.txt](requirements.txt)。导出图片和 PDF 使用 Playwright 与 Edge，可通过环境变量 `CHROMIUM_EXE` 指定本机 Chromium 系浏览器。

```powershell
python -m pip install -r requirements.txt
python -X utf8 work/read.py 9618 s21-11-qp 16
python -X utf8 work/read.py 9618 s21-11-ms 9 img120
python -X utf8 work/check.py
python -X utf8 work/verify_project.py
```

修改 MS 底稿后按需更新产物。以下示例更新第 7 单元网页、图片及整个第 4–7 单元 PDF 系列。当前脚本按第 4–7 单元配置，新增分册时还需扩展单元信息、目录、导航和检查范围。

```powershell
python -X utf8 Paper1/Source/MS/notes.py 7
python -X utf8 Paper1/Source/MS/guide.py
python -X utf8 Paper1/Source/MS/images.py 7
python -X utf8 Paper1/Source/MS/pdf.py
python -X utf8 work/ms_review.py
```

交付前检查页码、来源链接、灰色备选和图表显示。私密仓库包含用户手写样张及原始试卷，请按用户授权范围使用。
