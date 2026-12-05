# 随参考固件提供的第三方源码

板端参考应用的采集策略、换档、双通道整合、显示、校准及命令协议在本目录的独立 C 文件中。下表列出随附的厂商文件，构建时从本地引用。复制或分发工程时请保留这些许可证及原始版权声明。

| 本地路径 | 用途 | 固定版本与许可 |
|---|---|---|
| [vendor/device](vendor/device) | H753 寄存器、中断号、系统初始化和启动向量 | [ST STM32H7 CMSIS Device v1.10.6](https://github.com/STMicroelectronics/cmsis-device-h7/tree/v1.10.6)，[Apache 2.0](vendor/device/LICENSE.md) |
| [vendor/core](vendor/core) | Cortex-M7 内核与编译器接口 | [Arm CMSIS_5 5.9.0](https://github.com/ARM-software/CMSIS_5/tree/5.9.0)，[Apache 2.0](vendor/core/LICENSE.txt) |
| [vendor/hal](vendor/hal) | ST H7 的时钟、电源、ADC、DMA、Flash、NVIC 驱动和所需底层声明 | [ST STM32H7 HAL v1.11.5](https://github.com/STMicroelectronics/stm32h7xx-hal-driver/tree/v1.11.5)，[BSD 3-Clause](vendor/hal/LICENSE.md) |
| [stm32h7xx_hal_conf.h](stm32h7xx_hal_conf.h) | 由同版 HAL 配置模板启用本工程使用的模块 | 保留了模板自带的 ST 声明；[原版模板](vendor/hal/Inc/stm32h7xx_hal_conf_template.h) |

针脚、时钟输入及供电跳线核对 [UM2407](https://www.st.com/resource/en/user_manual/dm00499160-stm32h7-nucleo-144-boards-mb1364-stmicroelectronics.pdf)。双 ADC、时钟和寄存器详见 [RM0433](https://www.st.com/resource/en/reference_manual/rm0433-stm32h742-stm32h743753-and-stm32h750-value-line-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) 和 [H753 数据手册](https://www.st.com/resource/en/datasheet/stm32h753bi.pdf)。屏幕引脚核对[微雪 18366 原理图](https://files.waveshare.com/upload/1/18/2.4inch_LCD_Module_Sch.pdf)。
