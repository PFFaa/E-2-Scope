# E-2-Scope｜双通道简易数字示波器

**[打开 232 页整机操作手册](整机操作包/示波器整机操作手册.pdf?raw=1)**。手机点第一页的导航，或直接翻到第 205 页。第 206 页看三人分工，第 211 至 212 页按故障找原因，第 213 页选测试编号。原来第 1 至 204 页的页码不变。

**12 月 18 日周五**从屏幕线束试接的位置继续。先按第 37 至 40 页检查断电和主板方向，再分开焊接前端、接屏和写入程序。考试结束后集中测四组基础和十二组提高。

电脑上用支持附件的阅读器打开 PDF。附件里有完整的 E2-Scope-kit.zip 和单独的 e2scope.hex 程序文件。把压缩包全部解压后，双击「打开操作终端.cmd」就能检查工具和程序。24 个三维模型也保留在手册里。手机上不能转动模型时，可在电脑上打开[离线立体图鉴](整机操作包/立体图鉴/index.html)。

**双击本地 [图文项目书](docs/PROJECT_GUIDE.html)**。可离线阅读，打开后选择当前实验。现场卡可直接打印。

[最新执行计划](project/EXECUTION_PLAN.md) · [任务卡与里程碑](team/TASKS.md) · [去实验室前看这里](experiments/BENCH_SESSIONS.md)

|我现在要做什么|打开|
|---|---|
|只有实验室仪器时怎样练习|[现场双面卡 PDF](experiments/首次实验台卡.pdf) · [详细步骤](experiments/00-first-lab.md) · [空记录 CSV](test_data/records.csv)|
|收货、练焊、制作参赛前端、逐点查线|[硬件装配台](hardware/ASSEMBLY.html) · [已采购用料表](hardware/FINAL_BOM.md)|
|下载完整固件，或自己重新编译|[烧录说明](firmware/README.md) · [完整固件 HEX](firmware/images/e2scope.hex)|
|想知道这段程序在做什么|[逐块代码解读](docs/CODE_GUIDE.md) · [双通道接口约定](project/INTERFACE_CONTROL.md)|
|第一次让自制仪器看到真实信号|[项目书中的整机联调](docs/PROJECT_GUIDE.html#bringup)|
|保存暂停时的读数，用电脑再算一遍|[电脑工具](software/README.md) · [测量记录](test_data/README.md)|
|测完整机或准备答辩|[四组基础及十二组提高条件](experiments/EXPERIMENT_ROADMAP.md) · [赛前答辩口袋卡](team/DEFENSE.md)|
|查个人学习周报|[周报目录](docs/weekly_reports/)|
|平时备赛，想请助手帮忙认器材或看读数|[进实验室前准备](experiments/prompts/prelab.md) · [在实验台上排查](experiments/prompts/bench.md)|

**实物配置** 一块 NUCLEO-H753ZI、一块微雪 18366、一台参赛机。两块 BusBoard 分别练焊和制作参赛前端，五颗 OPA2320 中三颗装机、两颗备用。主板负责本地采集、计算和显示，电脑只作下载、调试与对照。

[当前验证范围](project/PROJECT_STATUS.md) · [官方赛题及模板](reference/NAVIGATION.md) · [参考程序来源与 AI 使用说明](docs/AI_USAGE.md)
