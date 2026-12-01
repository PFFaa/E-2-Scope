# 模块接口与联调约定

2026-12-01 · 规划基线 v0.1 · 两台机器执行同一接线和数据格式，各自保存校准系数。以下采样率、带宽和刷新时间为设计目标，实测栏待首次上板填写。

硬件原理与限值见[技术评审](../hardware/TECHNICAL_REVIEW.md)，备料见[两套采购清单](../hardware/FINAL_BOM.md)，实测表与判据见[实验路线](../experiments/EXPERIMENT_ROADMAP.md)。

## 1　接线

板型为 ST NUCLEO-H753ZI（MB1364），LCD 为 Waveshare 18366（ILI9341）。按模块丝印和连接器脚号接线。Nucleo 顶面 Zio 是母排，连接必须有相配的 2.54 mm 公针。引脚映射据 ST UM2407 Rev.6 表 18–21、H753 数据手册和 LCD 原厂图纸。

| 端口 | 主板脚位 | 电气接口与检查 |
|---|---|---|
| CH1 BNC 中心 → CH1 前端 → ADC | PA6，CN7-12（D12），ADC1_INP3 | 模拟输入，无上下拉，SPI1 MISO 留空。地线随模拟信号返回 |
| CH2 BNC 中心 → CH2 前端 → ADC | PB1，CN9-7（A3），ADC2_INP5 | 两路前端同结构，BNC 外壳共地 |
| LCD VCC / GND | CN8-7 3V3 / CN8-11 GND | 同一 3.3 V 供电、3.3 V 逻辑，缩短数字线，数字回流与模拟支线分开 |
| LCD CLK / DIN | PA5 CN7-10（D13）/ PB5 CN7-13（D22） | AF5 SPI1 单向发送，先慢速显示测试图，通过后逐档加速。固定使用 D22，绕开 D11 路由焊桥与 PA7 以太网复用 |
| LCD CS / DC / RST / BL | PD14 CN7-16 / PD15 CN7-18 / PF3 CN7-20 / PG12 CN10-2 | CS 低有效，DC 高为数据，RST 单独低脉冲，BL 高点亮模块板载晶体管，测量时维持常亮 |
| CH1 / CH2 量程读回 | PE9 CN10-4 / PE11 CN10-6 | 每路 MTS-202 一刀选择模拟反馈，另一刀在小档将 GPIO 接地。GPIO 内部上拉，宽档为 1、小档为 0。只在数字侧接地 |
| HOLD / VIEW | PE14 CN10-8 / PE13 CN10-10 | 两个常开按键分别接地，内部上拉，下降沿按下，消抖目标 20 ms，单次按压只生成一次动作 |
| 前端供电 / 模拟地 | CN8-7 的 3V3 分支 / CN10-3 AGND | 两块 BNC 地连接同一模拟地。板上 VREF+/AREF 只用于参考测量。每个双运放本地去耦 |
| 调试、外部 5 V | CN1 Micro-B，板载 ST-LINK | 电脑数据线下载时 JP2[1–2] STLINK，移除电源再换 JP2[7–8] CHGR，以独立 5 V USB 适配器上电。保留 SWD、VCP，下载线拔除后也要自动出波形 |

LCD 八芯插座按丝印依次为 VCC、GND、DIN、CLK、CS、DC、RST、BL。先在断电状态查接线和电源短路，再通电检查前端各测试点，然后接 ADC。两路输入均用于有共同参考地的低压实验信号。

## 2　模拟量、采样与校准

| 边界 | 双方约定 |
|---|---|
| 前端 → B | 两路均 DC 耦合。一级 120 kΩ 输入 / 30.1 kΩ 反馈，正端 1.32 V，理论输出约 1.651 − 0.25083·Vin。二级以 1.65 V 为基准，宽档 ×1、小档 ×10.09（909 Ω / 100 Ω）。0 V 输入时 ADC 约在半量程。正输入对应 ADC 码下降 |
| ADC → DMA | ADC1 主、ADC2 从，双规则同时模式，两通道同分辨率、同采样时间、同启动。DAMDF=0b10，结果右对齐、不左移，ADC12_CDR → 32 位数组，每字为同一时刻的两个样本，低 16 位 CH1、高 16 位 CH2。单独激励一路确认次序 |
| 时钟配置 | 标准档双 12 位，2.5+6.5 个有效 ADC 周期，13.50 MHz / 9 → 理论 1.50 MS/s/通道。高速档双 10 位，2.5+5.5 周期，25.60 MHz / 8 → 理论 3.20 MS/s/通道。以上指 ADC 实际转换时钟，B 记录板修订、时钟源（MB1364 默认 ST-LINK MCO 8 MHz，核对实板）、时钟分频/触发寄存器、有效样对数/时间、OVR 与 DMA 错误。低频可在标准档用更慢定时触发或经限带抽取，分别记录最终 fs |
| 缓存与所有权 | ADC DMA 使用 DMA1/2 可达 D2 SRAM，32 字节对齐，独立 MPU 非缓存区。示例缓冲每半块 4096 个样对，双半块共 32 KiB。DSP 仅处理已完成、仍归 CPU 的半块或其副本，像素刷新由独立缓冲驱动，新写入赶上消费则置数据缺口标志，重新起帧。不得从中断阻塞刷屏 |
| 换档 | 模拟档开关两极同时切换，读回稳定后更新配置代号，丢弃跨切换帧并重新触发。配置改变采样率或分辨率时先停 ADC/DMA、排空旧样本、按新分辨率重设转换/校准、重启同一对 ADC，数据侧仅发布稳定的新配置。HOLD 时保存原帧和原档，松开 HOLD 后重新采集 |
| 校准 → DSP | 每台、每路、每模拟档及 ADC 位深独立记录 `cal_id, board_id, ch, range, bits, slope_V_per_code, intercept_V, date, reference, record_id`。用至少两组已核对的输入电平求 Vin = slope·code + intercept，另留验证点。保留反相符号，合格校准的斜率应为负。若经扫频确定高频增益修正，应记录平滑的频响、适用频带及独立留出点，禁止按赛题频点返回预置值 |
| 通道相位 | 同源分路，先用等长线验证两通道同相，再交换导线/通道复核，记录同档固定延时及条件。异档未经校准则提示改同档。换机需重测 |

## 3　数据语义

分辨率、物理档位、输入端单位随帧传递。前端、采样、算法和显示四方对同一 `seq` 交叉检查，避免换档后的新读数套用旧系数。

| 对象 | 必备字段与单位 | 消费方与约束 |
|---|---|---|
| Frame | `seq, config_id, board_id, t0_us, fs_Hz, fs_source, bits, N_pairs, range[2], cal_id[2], flags, trigger_idx, cdr[N_pairs]` | `t0_us` 为第一样对的单调时间，`trigger_idx` 为帧内浮点样点或空。每路时间 t[i]=t0_us×1e−6+i/fs_Hz。fs_source 标注定时器计算或独立核验。OVR、DMA错误、样对异常、切档过渡帧不可用于正式读数 |
| 波形量 | `waveform, f_Hz, vpp_V, dc_V, rms_total_V, duty_pct, valid_mask` 分通道，含 `seq, config_id, cal_id` | 输入端物理 V，duty_pct 用 0–100，总 RMS 含偏置。识别不确定、过载、无锁或非方波占空比用无效字段，屏显“—” |
| 双通道 | `phase_signed_deg, phase_abs_deg` | 定义 CH2 超前 CH1 为正，以两通道同一频率复系数 arg(X2·conj(X1)) 求值，有符号值包到 (−180°,180°]，竞赛主读数显示绝对最小夹角 0–180°，复核用加/减相位与对调端口。仅对同频且两路足幅的信号发布 |
| 频谱 | `NFFT, fs_fft_Hz, bin_Hz, peak_Hz, magnitude[], amplitude_unit, window` | 横坐标 k·fs_fft/NFFT，去均值后用 Hann 窗，单边内点峰值电压 2·abs(X[k])/sum(w)，DC、Nyquist 不翻倍。C 端 CMSIS 快速实 FFT 输出的首对标量分别是 DC 与 Nyquist，单独拆开再求其余复数幅值。FFT、主峰以均匀原始或经抗混叠降采样的数据计算，频率估计可作峰值插值 |
| 复盘文件 | 同名 JSON 帧头 + CSV 列 `i,ch1_code,ch2_code` | Python 样例、C 固件与验收表读同一份记录，追加实测来源、输入/参考读数、固件 commit、模式。调试时用 SWD 或 VCP 停帧导出，不安排串口持续流式传输 12.8 MB/s 数据，测评断开电脑 |

## 4　触发、显示与端到端验收

1. 开机从 Flash 读本机系数，核对版本、完整性与对应板号，异常显示“待校准”。上电即进入 RUN，显示等待触发或实测结果。启动、采样、计算、按键、绘图均在板上完成。
2. 粗测优先用足够高的采样率查周期。跨多块累计上升沿或经限带降采样保留长窗，避免把低频无周期短帧判成直流，慢速档定期用高速短帧排除折叠高频。再用合适窗口精测，显示从同一触发点截约 3 周期（允许 2–5）。幅度不从绘图像素反推。多次过阈和插值测频，宽/小档由实际拨钮决定。
3. 正弦高频采用多周期正弦拟合（共同估计频率、直流量和正余弦系数），峰峰值由拟合幅值乘 2。方波按上下平台和滞回阈值判断，正极性输入的高电平时间用于占空比，三角波结合斜坡特征识别，直流偏置与总 RMS 取校准后完整周期的 mean(x)、sqrt(mean(x²))。仅 FFT 去均值。FFT 与实时波形切换，频域片段取自同一采集链。
4. HOLD 单击冻结波形、参数及原帧配置，再按恢复。VIEW 短按切视图，长按自动设置时基和垂直显示灵敏度，RUN 期间输入改变自动重捕获。显示时基、V/div、实际模拟档、RUN/HOLD、波形类型、参数与单位。双路相位页显示两路同一时基。以输入变化到第一帧正确且持续稳定为 <2 s 的内部验收，记录最慢值。
5. 联调按 CH1 单激励/CH2接地 → 对调 → 同相分路 → 正负已知相位 → 双幅值/负偏置与削顶 → HOLD 后切输入 → 独立电源冷启。同一帧用 Python 和板端算法比较，再单独用参考示波器评整机误差，软件一致性、台架准确度各自保存证据。

**原厂依据**　[ST 板级手册 UM2407](https://www.st.com/resource/en/user_manual/um2407-stm32h7-nucleo144-board-stmicroelectronics.pdf) · [H753 数据手册](https://www.st.com/resource/en/datasheet/stm32h753bi.pdf) · [参考手册 RM0433，ADC 双模式](https://www.st.com/resource/en/reference_manual/rm0433-stm32h742-stm32h743753-and-stm32h750-value-line-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) · [AN5354 表 12](https://www.st.com/resource/en/application_note/an5354-getting-started-with-16bit-adc-on-stm32h7-mcus-stmicroelectronics.pdf#page=14) · [AN4839 缓存一致性](https://www.st.com/resource/en/application_note/an4839-level-1-cache-on-stm32f7-series-and-stm32h7-series-stmicroelectronics.pdf) · [微雪 18366 原理图](https://files.waveshare.com/upload/1/18/2.4inch_LCD_Module_Sch.pdf)
