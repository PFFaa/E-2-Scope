# 插图、实物和文字的依据

- 初学者动作顺序参考 Adafruit 的 [Power Up Test](https://learn.adafruit.com/ladyadas-learn-arduino-lesson-number-0/power-up-test) 和 SparkFun 的 [Soldering Your First Component](https://learn.sparkfun.com/tutorials/how-to-solder-through-hole-soldering/soldering-your-first-component)。项目里的手部动作、现象与排查按本队实购物料重写。
- 主板连接器与电源帽位依据 ST [UM2407，MB1364](https://www.st.com/resource/en/user_manual/um2407-stm32h7-nucleo144-board-stmicroelectronics.pdf)。彩屏依据微雪 [18366 产品页](https://www.waveshare.com/product/displays/lcd-oled/2.4inch-lcd-module.htm) 和[电路与板面图](https://files.waveshare.com/upload/1/18/2.4inch_LCD_Module_Sch.pdf)。工程页使用了标明来源的局部图。
- 芯片与板材依据 [TI OPA2320](https://www.ti.com/lit/ds/symlink/opa2320.pdf)、[Nexperia BAS70-04](https://assets.nexperia.com/documents/data-sheet/BAS70-04.pdf) 和 [BusBoard 50 mil 贴片板](https://www.busboard.com/node/70)。同尺寸电阻和电容的数值以原袋货号为准，图鉴颜色帮助认形。
- 发生器与参考示波器依据 SIGLENT [SDG1000X 手册](https://siglentna.com/wp-content/uploads/dlm_uploads/2025/09/SDG1000X_UserManual_EN01J.pdf)、[两信号在仪器内部相加的操作图](https://siglentna.com/operating-tip/waveform-combination-and-adding-noise-to-sdgx/) 和 [SDS5000X 手册](https://siglentna.com/wp-content/uploads/2026/04/SDS5000X_UserManual_EN01F.pdf)。本机读数名对照交付固件 lcd.c，评分门槛对照本地《仪器仪表类_简易数字示波器与波形参数分析仪》。
- 已逐页核对队员给的 22 页示范手册。第 11–12 页的“按原理图”“对称复刻”、第 16 页转引完整针表和第 19 页假定出现特定校验字样，都不足以独立完成整机。新版给出两路逐格焊点、接线原图、全套命令和真实脚本行为。参考文档最后的仿写建议只作参考。
- Antigravity 对旧段落进行了独立新手语言审读，并另审新版台测页。按回意见区分“电源小帽”和“电脑传程序”，写明捏插头硬壳、逐行横跨两针、直接同轴与 10X 探头的区别，测偏置时先选 DC，再找 Mean 和 RMS。
- 技术交叉核验另纠正了三个容易误判的地方。JP5 决定主控用 1.8 V 或 3.3 V，要量实机电源和模拟参考。只激励 CH2 时用原始码验证；需要看时域屏时 CH1 要有周期波作触发。纯直流留出校准点用原码及当帧系数还原，不能拿 WAIT 的空白栏当读数。
- 立体图鉴是根据物料建立的认件模型。精确开孔使用手里的零件描轮廓，袋签和仪表实读决定元件数值。打印图始终可见。原生 PRC 采用 [Asymptote oPRCFile](https://github.com/vectorgraphics/asymptote/tree/master/prc)，PDF 注释结构依据 [Adobe 3D SDK 文档](https://opensource.adobe.com/dc-acrobat-sdk-docs/library/plugin/Plugins_3D_samples.html)；电脑阅读器对旋转功能的支持有差别。
- Windows x64 随包运行环境使用 Python 官网的嵌入版、PyPI 的 NumPy 与 pySerial 发行文件。其版本、源件摘要与各自许可证保存在 tools/runtime-win64.zip 内。ST 下载器使用电脑上安装的 STM32CubeProgrammer 或 STM32CubeIDE 随附版本。[ST 官方下载页](https://www.st.com/en/development-tools/stm32cubeprog.html)

- 操作包同时附有 [xPack OpenOCD 0.12.0-7 Windows x64 原版](https://github.com/xpack-dev-tools/openocd-xpack/releases/tag/v0.12.0-7)，用目标 STM32H7 双存储区配置执行写入、验证、复位。完整发行包保留许可证与构建信息，[发行工程与对应源清单](https://github.com/xpack-dev-tools/openocd-xpack/tree/v0.12.0-7)可查。
- 随包的主板参考程序和电脑波形分析程序由 Codex 编写。主板启动文件和驱动使用 ST 与 Arm 的代码。包中的 e2scope.hex 是这版主板源码的编译结果。电脑上已核对文件并用模拟波形做过检查。实机读数需要和当次板号、程序版本一起记录。Codex 也参与了输入电路设计，并据此绘制装配图、编写手册。
