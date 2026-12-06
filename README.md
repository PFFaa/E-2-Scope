# E-2-Scope｜双通道简易数字示波器

器件还没备齐时，先借信号源、参考示波器和一根 BNC 公对公线，完成方波与正弦波的台架记录。

**从 [204 页整机操作手册 PDF](整机操作包/示波器整机操作手册.pdf?raw=1) 开始。** PDF 内附完整执行包。也可从 GitHub 下载整个仓库并解压，再双击 [离线立体图鉴](整机操作包/立体图鉴/index.html) 的 `index.html`。

**双击本地 [图文项目书](docs/PROJECT_GUIDE.html)**。可离线阅读，打开后选择当前实验；现场卡可直接打印。

[团队执行计划（3 周交作品）](project/EXECUTION_PLAN.md) · [任务卡与里程碑](team/TASKS.md) · [台架预约与走法](experiments/BENCH_SESSIONS.md)

|我现在要做什么|打开|
|---|---|
|第一次到台，器件都没到|[现场双面卡 PDF](experiments/首次实验台卡.pdf) · [详细步骤](experiments/00-first-lab.md) · [空记录 CSV](test_data/records.csv)|
|收货、练焊、制作参赛前端、逐点查线|[硬件装配台](hardware/ASSEMBLY.html) · [已采购用料表](hardware/FINAL_BOM.md)|
|下载完整固件，或自己重新编译|[烧录说明](firmware/README.md) · [完整固件 HEX](firmware/images/e2scope.hex)|
|想知道这段程序在做什么|[逐块代码解读](docs/CODE_GUIDE.md) · [双通道接口约定](project/INTERFACE_CONTROL.md)|
|第一次让自制仪器看到真实信号|[项目书中的整机联调](docs/PROJECT_GUIDE.html#bringup)|
|校准、导出数据、与同帧计算对照|[电脑工具](software/README.md) · [测量记录](test_data/README.md)|
|跑完全题或准备答辩|[四组基础及十二组提高条件](experiments/EXPERIMENT_ROADMAP.md) · [赛前答辩口袋卡](team/DEFENSE.md)|
|查个人学习周报|[周报目录](docs/weekly_reports/)|
|平时备赛，想请助手帮忙认器材或看读数|[进实验室前准备](experiments/prompts/prelab.md) · [在实验台上排查](experiments/prompts/bench.md)|

**实物配置** 一块 NUCLEO-H753ZI、一块微雪 18366、一台参赛机。两块 BusBoard 分别练焊和制作参赛前端，五颗 OPA2320 中三颗装机、两颗备用。主板负责本地采集、计算和显示，电脑只作下载、调试与对照。

[当前验证范围](project/PROJECT_STATUS.md) · [官方赛题及模板](reference/NAVIGATION.md) · [参考程序来源与 AI 使用说明](docs/AI_USAGE.md)
