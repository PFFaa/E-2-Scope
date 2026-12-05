# 硬件立体图鉴

整夹复制到电脑，双击 [index.html](index.html)。选择器件，拖动翻转，滚轮或双指缩放。点“底面”检查开关焊脚，点“实物特征”会把对应的屏幕或原型板背面翻到眼前。手机应把整夹保存在可读取相邻文件的浏览器中打开。

每件器材可在右侧单独保存 GLB，用支持 glTF 2.0 的三维查看器打开。共 62 件，包含每个已订电阻、电容值，按键帽与导线的两个颜色，转接板、端口、机械件、耗材、自备物料与台架工具。螺丝、螺母、螺柱各有一组模型，每组从左到右并排显示 M2、M2.5、M3 三枚，螺纹标称直径按相同比例放大。点标号可读尺寸。实际长度、高度、螺距与配合请核包签和到货件。

## 图与实物如何对应

图为教学用的简化立体模型。主板依据 MB1364 断电认口、查跳帽，屏幕从厂商原理图所示的背面读八芯。导线颜色、转接板孔形和厂商批次可能变化，装配以实物丝印、包签、通断表和实际尺寸为准。电阻、电容可能外观相同，图鉴保留每袋单位和用途。模型还原接线识别特征，加工盒体请量到货零件。

- 主板接头与电源跳帽按 ST UM2407 图 4 及电源选择章节绘制。[ST 官方手册](https://www.st.com/resource/en/user_manual/um2407-stm32h7-nucleo144-boards-mb1364-stmicroelectronics.pdf)
- 屏幕背面 J2 为八芯插座，J1 为同名焊盘。将背面印字朝正，从上到下为 VCC、GND、DIN、CLK、CS、DC、RST、BL。[Waveshare 原理图与背面布局](https://files.waveshare.com/upload/1/18/2.4inch_LCD_Module_Sch.pdf)
- 方格原型板顶面为独立方盘，背面为连续地铜，穿孔需要两面焊。[BusBoard SP1-50x50-G](https://www.busboard.com/node/70)
- OPA 和 BAS 的定位来自对应订货型号的顶视图与引脚表。[TI OPA2320](https://www.ti.com/lit/ds/symlink/opa2320.pdf) · [Nexperia BAS70-04](https://assets.nexperia.com/documents/data-sheet/BAS70-04.pdf)

## 模型与印刷图版

[模型目录](models/) 中每件一个 GLB。网格使用 glTF 2.0 标准米制、Y 轴朝上，含三角索引、顶点、法线、材质及颜色。GLB 的 `extras` 写入器件 ID、规格、依据与热点坐标。[catalogue.json](catalogue.json) 按 ID 关联文件和中文名。[pages.json](pages.json) 中每页的 `parts` 按本页模型顺序给出 ID，`art` 对应整页静态识别图。第 6、12、18、24 页要求实物交叉核验。`offline` 下的脚本提供与 GLB 完全相同的字节，让浏览器用本地文件打开时也能载入模型。

在本目录执行 `python -B -X utf8 build_atlas.py` 可用 Python 标准库重建全部模型与图版。执行 `python -B -X utf8 verify_assets.py` 可核对三角索引、法线、所有印刷图、62 份独立模型与对应的离线副本。

