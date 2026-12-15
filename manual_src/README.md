# 怎样维护整机手册

在仓库根目录操作。读手册、装配和测试都不需要重做 PDF。

## 找到要改的地方

|内容|编辑位置|
|---|---|
|现场用什么、怎样做、哪里不对|[field_cards.txt](field_cards.txt) 存放各组操作。标题后依次是图名、负责队员、图鉴物品和旧页号。每条动作右边写实际应看到的现象。|
|接线、角色、步骤去向、旧页跳转|[field.py](field.py) 从 [实物接线目录](../hardware/drawings/) 读表。编号 W1 到 W56 的页由接线表生成。旧手册可查 [页码对照](PAGE_MAP.md)。|
|孔位图、器件图和操作图|[field_art.py](field_art.py) 生成矢量图。三维原件放在 [atlas/prc](atlas/prc/)，离线图鉴的入口在 [atlas](atlas/)。|
|离线图文项目书|[build_guide.py](../docs/build_guide.py) 读取同一份操作数据和项目文档。|
|附件与表单|[field_pdf.py](field_pdf.py) 生成排版、书签、填写框、三维视图、附件和文件清单。[print_field.cjs](print_field.cjs) 负责检查页面内容是否超出边界。|

## 生成一次手册

制作电脑需要 Windows、中文字体、Edge、Python 3 和 Node.js。已有相同环境可以跳过依赖安装。命令中的临时目录只用来安装排版工具，避免把依赖加到参赛仓库。

```powershell
python -m pip install pymupdf mistune beautifulsoup4
$tools = Join-Path $env:TEMP 'e2-manual-tools'
npm install --prefix $tools playwright
$env:NODE_PATH = Join-Path $tools 'node_modules'
python manual_src/field_pdf.py
```

该命令会更新 `field.js`、`field_art`、页码对照、两份网页和整机操作包。请从完整检出的仓库运行，保留操作包里已有的离线运行库与三维图鉴资源。若要看中间生成的排版，请给命令增加 `--work` 和一个仓库外的空文件夹路径。旧的 `mobile_manual.py` 和 `publish.py` 仅供查历史版本。

## 更新后怎样检查

- 输出应为 96 页，每组最多六步。随机点章节、分工索引和返回按钮，核对目标标题。使用手机阅读器时查看平面图。需要交互三维时，用桌面阅读器或附件中的离线图鉴。
- 从成品 PDF 取出 `E2-Scope-kit.zip`，解压后核对 `SHA256SUMS.txt`。随附程序与 `firmware/images/e2scope.hex` 的完整指纹应一致。
- 在解压目录运行 `.\写入主板.cmd -Kind reference -CheckOnly -Offline`。这一步只查文件。测试编译版、定稿版时，各自使用对应的清单，不可把一种文件改名充当另一种。
- 生成手册不会封存参赛定稿。仓库有完整定稿时才会附上相应文件。编译缓存、日志、个人实测与个人工作台不随手册发布。
