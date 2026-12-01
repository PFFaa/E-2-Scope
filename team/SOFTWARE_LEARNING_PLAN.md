# 团队软件与学习路线

负责人在 Windows 上验证了 CPython 3.14.6、NumPy 2.5.4、SciPy 1.18.1、Matplotlib 3.11.2 和 LTspice 26.1.1。小数组 FFT 与 1 V 输入、两只等值电阻的直流分压算例均已运行；这两项只验证工具。当前 STM32 工程的编译、下载、断点与脱机启动仍待在开发板上验收。

|谁使用|工具与版本参考|最小用途与验收|
|---|---|---|
|全员|GitHub Desktop 3.7.1 或 Git；任一 Markdown 编辑器|能拉取团队仓库、查看差异，用本人账号提交周报和真实工作记录。|
|A|LTspice 26.1.1|只练直流工作点、瞬态、交流扫频；先算一个分压点，再在正式前端模型中核对偏置、增益和带宽。|
|B|STM32CubeIDE 2.3.0、板载 ST-LINK；使用 .ioc 时配独立 STM32CubeMX 和 STM32CubeH7 固件包|导入工程、构建、下载、停在断点，随后产出两路同步的原始 ADC 帧。记录实际工具链与板号。|
|C（负责人）|Python 3.14.6 与上述科学计算库、VS Code 1.132.0、与 B 相同的 MCU 工具链|Python 生成参考和误差表，C 实现板端算法；对同一帧比对两端结果。uv 与 Python 3.12 可用于另建可复现环境。|
|C 主编、A/B 供稿|XeLaTeX 和比赛报告模板|在工作副本中编译中文、表格与图片；提交源文件、图片和成品 PDF。|

## 每人只学本周手上的步骤

|成员与时段|约用时、最少操作|可以结束学习的证据|
|---|---|---|
|三人，12/1–6|每人 15–25 min。GitHub Desktop 添加已有仓库，确认自己的账号和分支，在个人目录编辑周报，查看 diff、提交、同步。若以私有仓库协作，核对邀请是否已接受。|每人能自行找回一次提交的哈希、差异及对应证据。负责人不代交。|
|A，第一次软件练习|20–30 min。LTspice 画 1 V、两个 1 kΩ 的串联分压，运行 .op，读中点 0.5 V。然后在模型副本画一路前端，设 1 kHz 正弦和扫频，测一级直流工作点与幅频。|能指出地、偏置、反馈与输出。若使用理想运放，标注模型限制；核对 TI 模型的电源与引脚映射后再比较 500 kHz 幅度。记录仿真设置，禁止作为台架实测。|
|B，12/4 或器材到货后|首次 30–45 min。IDE 导入与板兼容的最小工程，先 Build，看第一条真实报错，再接板用 ST-LINK 写入并命中断点；断开电脑改独立供电冷启。下次仅配两路 ADC、DMA 和一帧串口调试输出。|保存编译器版本、构建日志、板号、下载/断点结果。输出 CH1/CH2 顺序明确的原始样对，不以 GPIO 闪灯代替采样验收。构建失败时保存第一条错误及完整日志。|
|负责人，四级前只做一个算例|20–35 min。用现存 Python 合成一个带偏置正弦，记录设定的采样率、周期数、样本单位。计算均值、峰峰值、含 DC 的 RMS，对照手算值。|1 kHz、2 Vpp、+1 V 举例，理论总 RMS 约 1.2247 V；改振幅和偏置后仍算对。提交源参数与输出并标“合成”。|
|B 与负责人，12/14–18 或考后|每次 30–45 min。C 在 PC 用同一数组对照 Python，在 MCU 用 float32/CMSIS-DSP 运行同一算法。B 只负责将成对数据提供给 C；负责人负责嵌入式测量与 UI 逻辑的最终验收。|对照一帧的 f、Vpp、总 RMS、FFT 两峰幅比。阈值失败能定位为字节顺序、反相校准、窗函数、直流处理或计算问题。|
|全员，12/19–1/7|每周约 20–40 min，临考只整理真实记录、周报与下周阻塞。|无需刷课或额外实验时数。|
|全员，1/8–18|A 用 SDS/SDG 验证模拟输出，B 测有效采样率和独立运行，C 对照同帧 Python/板端算法；C 在 XeLaTeX 模板副本改一张表和图，连续编译至引用正确，打包 .tex+配图+PDF。|三人分别用另一台装置或干净工作目录复现自己的步骤，个人能独立讲清一次失败的定位。每人 5–8 min 无 AI 演练。|

## 遇到具体问题时的官方入口

- 提交、拉取、同步与差异视图：[GitHub Desktop](https://docs.github.com/en/desktop)。
- 配置与下载入口：[ST NUCLEO-H753ZI](https://www.st.com/en/evaluation-tools/nucleo-h753zi.html) · [ST 关于 CubeIDE 与 CubeMX 分离的说明](https://community.st.com/stm32cubeide-mcus-28/stm32cubeide-2-0-0-released-159542) · [ST 官方 CubeH7 示例](https://github.com/STMicroelectronics/STM32CubeH7)。
- 建模只看 .op、.tran、.ac：[ADI LTspice](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html) · [TI 运放及模型](https://www.ti.com/product/OPA2320)。
- Python 与板端 FFT 对照：[NumPy rfft](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfft.html) · [Arm CMSIS-DSP 实数 FFT](https://arm-software.github.io/CMSIS-DSP/latest/group__RealFFT.html)。确认 CMSIS 首项打包的 DC/Nyquist 与 NumPy 输出格式差异。
- 中文报告编译：[赛方 XeLaTeX 模板](../reference/official/设计报告模板/第三届E2杯_作品设计报告模板.tex) · [XeLaTeX 使用说明](https://www.overleaf.com/learn/latex/XeLaTeX)。
