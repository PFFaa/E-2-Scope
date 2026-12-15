# 硬件制作

[打开本地装配手册](ASSEMBLY.html)。已经试过的焊接不再练习。先核实参赛板的元件和两路接线。输入板先单独通电。撤掉电源夹后改由主板供电，在主板外量完六组输出才断电接入。校准和实测通过后装盒复测。下载整个仓库后双击 HTML 可离线阅读。

|需要做什么|打开|
|---|---|
|领件和认料号|[实际物料与分配](FINAL_BOM.md)|
|看第一、第二路和整机原理|[A4 六页图纸](drawings/print.pdf)|
|按顶面坐标焊接及检查底地|[顶面器件](drawings/pads-top.svg) · [背面地](drawings/pads-bottom.svg) · [顶面桥线](drawings/wires-top.svg)|
|查逐脚网络、逐线焊点|[离线查询](drawings/tables.html) · [引脚 CSV](drawings/pins.csv) · [焊线 CSV](drawings/jumpers.csv)|
|理解计算或查固件引脚|[硬件计算](TECHNICAL_REVIEW.md) · [配套接口](../project/INTERFACE_CONTROL.md)|

新增装配资料按 1 主板、1 屏、3 颗装机及 2 颗备用运放设计。测试页的预期值用于定位故障，实测值由队员在对应机号下记录。图纸均可直接编辑 SVG；重生图表依次运行 `python drawings/board.py`、`python drawings/schematic.py`、`python drawings/guide.py`，最后在浏览器打开并打印 `drawings/print.html`。
