# 电脑端生成、回放与板端算法对照

使用操作包时，双击「打开操作终端.cmd」即可在解压目录使用 Python 和 NumPy。使用自己的电脑环境时，在仓库根目录先运行以下命令的第一行安装依赖。后两行仅用于没有实物记录、需要核对软件时。

```powershell
python -m pip install -r software/requirements.txt
python software/scope_ref.py generate R2 demo_r2
python software/scope_ref.py replay demo_r2
```

第一条示例生成一帧标了 `synthetic` 的 1 kHz 三角波，2.00 Vpp、**−0.50 V** 偏置。第二条读入同名前缀的 JSON 帧头及 CSV 数据；留意 `dc_V` 约 −0.50、`rms_total_V` 约 0.764，均为电脑例子。可替换为 B1–B4、H1/H2、S1/S2、D1/D2、R1/R2、F1/F2、P1/P2。请使用自己的新文件名前缀，避免覆盖先前的数据。

## 四块代码怎样配合

|打开|看什么|如何复核|
|---|---|---|
|[scope_ref.py](scope_ref.py) 的 `synth`|根据幅度、频率、偏置和相位生成波形，再用设计斜率与位深量化成两个通道的原始数字。|换 D1、D2 比较高平台持续时间；换 R2 看负偏置。|
|同文件的 `decode`|输入端电压 = 本通道斜率 × ADC 码 + 截距。检查位深、帧长、帧有效性和索引。|同一帧用实物校准的两路系数，别用示例系数代替实测。|
|同文件的 `measure` 和 `peaks`|从采样值找周期、波形类别、幅度、平均值与总有效值。NumPy 用独立的最小二乘和快速傅里叶变换算频谱与相位。|`spectrum` 的频率单位 Hz，幅度是峰值 V。算幅度比时，两峰使用相同单位。|
|[check_dsp.py](check_dsp.py) 和 [实际板端算法](../firmware/dsp.c)|把同一帧校准电压交给实际 C 函数与桌面参考程序，逐项检查 16 个条件，在不同起相下重复，并检查直流和盲点。|这一步验证程序数学处理，真实输入阻抗、噪声、频响和显示响应要上台测。|

### 在电脑上重跑 C 对照

Windows：在 x64 Native Tools Command Prompt（MSVC）中从仓库根目录运行 `software\build_host_test.cmd`。在可用 gcc 的 Linux 上：

```sh
cc -std=c11 -O2 -shared -fPIC firmware/dsp.c -lm -o /tmp/e2scope-dsp.so
python software/check_dsp.py /tmp/e2scope-dsp.so
```

[实机烧录与串口记录](../firmware/README.md) · [实验数据保存方式](../test_data/README.md)

### 用这次的 C 源码与 Python 处理同一批数据

在 Windows 需要 Visual Studio 的“使用 C++ 的桌面开发”组件，其他平台使用系统 C 编译器。它编译的是本机可运行的算法库，不向开发板发命令。

```powershell
python software/compare_frame.py
python software/compare_frame.py test_data/run01/B1
python software/frame_mean.py test_data/run01/B1
```

第一行只做电脑检查，覆盖 48 组生成输入和 9 种异常。第二行和第三行需要先取得下面的真实文件。第二行比较两种算法，第三行列出各通道未经换算的平均数字。校准时用稳定直流采样，不能把示例中的交流波形用作校准点。

### 抓一帧真实数据

1. 让屏幕捕获有效波形。按红钮暂停，确认左上角显示 HOLD，通过主板的 ST-LINK USB 数据口连接电脑，找出对应虚拟 COM 口，关闭占用该端口的串口监视器。
2. 若自己的环境缺少串口库，可运行 `python -m pip install pyserial`。例如对应 COM5，运行 `python software/capture.py --port COM5 test_data/run01/B1`。脚本以 115200 波特发 DUMP，保留原始串口文本，并按帧中真实的位深、采样率、原始双路码和校准系数生成 JSON/CSV。
3. 已有原始终端日志，可运行 `python software/capture.py --log B1_uart.txt test_data/run02/B1`。接收记录需含 BEGIN、表头、连续样对和 END。返回 NO FRAME 就恢复 RUN、取得稳定帧后重试。帧异常或名义系数不可当作校准完的精度记录。
4. 运行 `python software/scope_ref.py replay test_data/run01/B1`，用同帧对照装置屏；另记录信号输入端参考仪真值。对齐这一帧再看 DC/RMS 与相位。

### 用两次真实读数求校准系数

板号、通道、量程和位深保持相同。在两个相隔足够远又未削顶的稳定直流输入上读取参考仪实际端口电压和该通道的平均原始码。运行 `python software/calibrate.py 通道 物理档 位深 码A 伏A 码B 伏B`。通道 1/2，档 0 宽、1 小，位深 10/12。把输出的 CAL 行发到板上，再用另外一个未参与拟合的输入核验，正确后按固件说明 SAVE。观察原始码时结合 DUMP，计算目标列均值；例如 `python -c "import numpy as n; a=n.loadtxt('B1.csv',delimiter=',',skiprows=1); print(a[:,1:].mean(axis=0))"`。使用 DC 校准记录；不能拿任意交流信号的瞬时样本拟合。
