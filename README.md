# E-2-Scope · 双通道简易数字示波器

**[下载 96 页整机操作手册](整机操作包/示波器整机操作手册.pdf?raw=1)**　[图文项目书](docs/PROJECT_GUIDE.html)　[按分工找操作](team/TASKS.md)　[已完成和待核对的部分](project/PROJECT_STATUS.md)

屏幕背面的白插头已经装好。先留着它。看远离屏幕的那一头，按第 8 页辨认是针还是孔。手里已有分线，直接看第 11 页。屏已正常显示，先查第 38 页的程序来源和第 43 页的运行结果。

|手边要做的事|手册页码|可以直接打开的文件|
|---|---|---|
|核对屏线、按钮、输入板和开关|3–36|[装配图](hardware/ASSEMBLY.html) · [物料](hardware/FINAL_BOM.md) · [逐脚逐线查询](hardware/drawings/tables.html)|
|核对准备写入的程序|37–42|[文件选择与烧录](firmware/README.md) · [随包参考文件](firmware/images/e2scope.hex)|
|核对小屏、按键和串口|43–48|[程序逐块解读](docs/CODE_GUIDE.md) · [硬件与代码对应表](project/INTERFACE_CONTROL.md)|
|分开给两块板通电，确认小板的输出范围|49–61|[操作顺序](project/EXECUTION_PLAN.md) · [台上检查](experiments/BENCH_SESSIONS.md)|
|保存同一批采样，核对八种换算|62–69|[电脑复算与校准](software/README.md) · [原始数据说明](test_data/README.md)|
|查四组基础和十二组提高|70–86|[每一组的设置和误差](experiments/EXPERIMENT_ROADMAP.md) · [空白记录表](test_data/records.csv)|
|装盒、独立供电、复测和提交|87–96|[答辩与材料](team/DEFENSE.md) · [周报](docs/weekly_reports/)|

## 只有一份 PDF 也能用

在支持附件的电脑阅读器中，展开回形针图标。保存 `E2-Scope-kit.zip`，把里面的文件全部解压到可写的本地文件夹。双击「打开操作终端.cmd」检查随包环境。另附的 `e2scope.hex` 是参考程序，重新编译后的文件在另一个目录。

手机上看静态图和可点击的目录。电脑上下载仓库后，可直接打开[离线立体图鉴](整机操作包/立体图鉴/index.html)，拖动器材看正反面。手册还保留 24 个可转动的模型。

## 这台机器怎样工作

两路输入分别经过自制电路，主板同时读取两路电压，在本机计算参数并画到彩屏上。电脑只用于构建、检查和排错。是否已在实物上达到题目要求，以同一台机器的真实结果为准。

[官方赛题、章程和报告模板](reference/NAVIGATION.md) · [原手册 232 页对照](manual_src/PAGE_MAP.md) · [工程变更](project/CHANGELOG.md) · [程序和设计资料来源](docs/AI_USAGE.md) · [备赛时核对材料](experiments/prompts/prelab.md) · [备赛时排查故障](experiments/prompts/bench.md)
