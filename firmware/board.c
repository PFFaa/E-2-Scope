#include "board.h"
#include <string.h>

const char *clock_source = "HSI64";
static ADC_HandleTypeDef adc[2];
static DMA_HandleTypeDef dma;
static volatile int block_ready;
static volatile uint32_t observed_cycles, acquisition_start;
static volatile unsigned key_events;
static int keys_ready;
static uint32_t sequence;
static uint32_t __attribute__((section(".capture"), aligned(32))) pairs[2 * SAMPLES];
const uint32_t *const raw_samples = pairs;

static void gpio(GPIO_TypeDef *port, unsigned pin, unsigned mode, unsigned pull, unsigned af) {
    const unsigned shift = 2 * pin;
    MODIFY_REG(port->MODER, 3u << shift, mode << shift);
    MODIFY_REG(port->PUPDR, 3u << shift, pull << shift);
    MODIFY_REG(port->OSPEEDR, 3u << shift, 2u << shift);
    MODIFY_REG(port->AFR[pin / 8], 15u << (4 * (pin % 8)), af << (4 * (pin % 8)));
}
static void buttons_tick(void) {
    static uint8_t history[2] = {255, 255}, down[2];
    static uint32_t pressed;
    const uint32_t bits = GPIOE->IDR;
    for (unsigned i = 0; i < 2; i++) {
        history[i] = (uint8_t)((history[i] << 1) | ((bits >> (14 - i)) & 1));
        if (!history[i] && !down[i]) {
            down[i] = 1;
            if (i == 0)
                key_events |= 1;
            else
                pressed = HAL_GetTick();
        }
        if (history[i] == 255 && down[i]) {
            down[i] = 0;
            if (i == 1)
                key_events |= HAL_GetTick() - pressed >= 600 ? 4 : 2;
        }
    }
}
void SysTick_Handler(void) {
    HAL_IncTick();
    if (keys_ready)
        buttons_tick();
}
unsigned take_keys(void) {
    uint32_t state = __get_PRIMASK();
    __disable_irq();
    unsigned e = key_events;
    key_events = 0;
    __set_PRIMASK(state);
    return e;
}
uint32_t read_range(unsigned ch) {
    return !(GPIOE->IDR & (1u << (ch ? 11 : 9)));
}

static int set_clocks(void) {
    if (HAL_PWREx_ConfigSupply(PWR_LDO_SUPPLY) != HAL_OK)
        return 0;
    __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);
    uint32_t t = HAL_GetTick();
    while (!__HAL_PWR_GET_FLAG(PWR_FLAG_VOSRDY))
        if (HAL_GetTick() - t > 100)
            return 0;
    RCC_OscInitTypeDef osc = {0};
    osc.OscillatorType = RCC_OSCILLATORTYPE_HSE;
    osc.HSEState = RCC_HSE_BYPASS;
    int external = HAL_RCC_OscConfig(&osc) == HAL_OK;
    clock_source = external ? "HSE8" : "HSI64";
    memset(&osc, 0, sizeof(osc));
    osc.OscillatorType = RCC_OSCILLATORTYPE_HSI;
    osc.HSIState = RCC_HSI_ON;
    osc.HSICalibrationValue = RCC_HSICALIBRATION_DEFAULT;
    osc.PLL.PLLState = RCC_PLL_ON;
    osc.PLL.PLLSource = external ? RCC_PLLSOURCE_HSE : RCC_PLLSOURCE_HSI;
    osc.PLL.PLLM = external ? 4 : 32;
    osc.PLL.PLLN = 384;
    osc.PLL.PLLP = 2;
    osc.PLL.PLLQ = 8;
    osc.PLL.PLLR = 2;
    osc.PLL.PLLRGE = RCC_PLL1VCIRANGE_1;
    osc.PLL.PLLVCOSEL = RCC_PLL1VCOWIDE;
    if (HAL_RCC_OscConfig(&osc) != HAL_OK)
        return 0;
    RCC_ClkInitTypeDef clk = {0};
    clk.ClockType = RCC_CLOCKTYPE_SYSCLK | RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_D1PCLK1 |
                    RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2 | RCC_CLOCKTYPE_D3PCLK1;
    clk.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
    clk.SYSCLKDivider = RCC_SYSCLK_DIV1;
    clk.AHBCLKDivider = RCC_HCLK_DIV2;
    clk.APB1CLKDivider = RCC_APB1_DIV2;
    clk.APB2CLKDivider = RCC_APB2_DIV2;
    clk.APB3CLKDivider = RCC_APB3_DIV2;
    clk.APB4CLKDivider = RCC_APB4_DIV2;
    if (HAL_RCC_ClockConfig(&clk, FLASH_LATENCY_4) != HAL_OK)
        return 0;
    RCC_PeriphCLKInitTypeDef p = {0};
    p.PeriphClockSelection = RCC_PERIPHCLK_ADC | RCC_PERIPHCLK_SPI1;
    p.AdcClockSelection = RCC_ADCCLKSOURCE_PLL2;
    p.Spi123ClockSelection = RCC_SPI123CLKSOURCE_PLL;
    p.PLL2.PLL2M = osc.PLL.PLLM;
    p.PLL2.PLL2N = 240;
    p.PLL2.PLL2P = 8;
    p.PLL2.PLL2Q = 8;
    p.PLL2.PLL2R = 8;
    p.PLL2.PLL2RGE = RCC_PLL2VCIRANGE_1;
    p.PLL2.PLL2VCOSEL = RCC_PLL2VCOWIDE;
    return HAL_RCCEx_PeriphCLKConfig(&p) == HAL_OK;
}
int board_start(void) {
    /* The DMA buffer resides in D2 SRAM. Leave D-cache off, so DMA and CPU see the same words. */
    SCB_EnableICache();
    HAL_Init();
    if (!set_clocks())
        return 0;
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_GPIOD_CLK_ENABLE();
    __HAL_RCC_GPIOE_CLK_ENABLE();
    __HAL_RCC_GPIOF_CLK_ENABLE();
    __HAL_RCC_GPIOG_CLK_ENABLE();
    __HAL_RCC_ADC12_CLK_ENABLE();
    __HAL_RCC_DMA1_CLK_ENABLE();
    __HAL_RCC_TIM2_CLK_ENABLE();
    __HAL_RCC_D2SRAM1_CLK_ENABLE();
    gpio(GPIOA, 6, 3, 0, 0);
    gpio(GPIOB, 1, 3, 0, 0);
    gpio(GPIOA, 5, 2, 0, 5);
    gpio(GPIOB, 5, 2, 0, 5);
    GPIOD->BSRR = (1u << 14) | (1u << 15);
    GPIOF->BSRR = 1u << 3;
    gpio(GPIOD, 14, 1, 0, 0);
    gpio(GPIOD, 15, 1, 0, 0);
    gpio(GPIOF, 3, 1, 0, 0);
    gpio(GPIOG, 12, 1, 0, 0);
    gpio(GPIOE, 9, 0, 1, 0);
    gpio(GPIOE, 11, 0, 1, 0);
    gpio(GPIOE, 14, 0, 1, 0);
    gpio(GPIOE, 13, 0, 1, 0);
    gpio(GPIOD, 8, 2, 0, 7);
    gpio(GPIOD, 9, 2, 1, 7);
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
    DWT->LAR = 0xc5acce55;
    DWT->CYCCNT = 0;
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
    dma.Instance = DMA1_Stream0;
    dma.Init.Request = DMA_REQUEST_ADC1;
    dma.Init.Direction = DMA_PERIPH_TO_MEMORY;
    dma.Init.PeriphInc = DMA_PINC_DISABLE;
    dma.Init.MemInc = DMA_MINC_ENABLE;
    dma.Init.PeriphDataAlignment = DMA_PDATAALIGN_WORD;
    dma.Init.MemDataAlignment = DMA_MDATAALIGN_WORD;
    dma.Init.Mode = DMA_CIRCULAR;
    dma.Init.Priority = DMA_PRIORITY_VERY_HIGH;
    dma.Init.FIFOMode = DMA_FIFOMODE_DISABLE;
    if (HAL_DMA_Init(&dma) != HAL_OK)
        return 0;
    HAL_NVIC_SetPriority(DMA1_Stream0_IRQn, 2, 0);
    HAL_NVIC_EnableIRQ(DMA1_Stream0_IRQn);
    HAL_NVIC_SetPriority(ADC_IRQn, 3, 0);
    HAL_NVIC_EnableIRQ(ADC_IRQn);
    keys_ready = 1;
    return 1;
}

static volatile uint8_t rx[256], rx_head, rx_tail;
void serial_start(void) {
    __HAL_RCC_USART3_CLK_ENABLE();
    USART3->CR1 = 0;
    USART3->BRR = (HAL_RCC_GetPCLK1Freq() + 57600) / 115200;
    USART3->CR1 = USART_CR1_TE | USART_CR1_RE | USART_CR1_UE | USART_CR1_RXNEIE_RXFNEIE;
    HAL_NVIC_SetPriority(USART3_IRQn, 5, 0);
    HAL_NVIC_EnableIRQ(USART3_IRQn);
}
void USART3_IRQHandler(void) {
    if (USART3->ISR & USART_ISR_ORE)
        USART3->ICR = USART_ICR_ORECF;
    if (USART3->ISR & USART_ISR_RXNE_RXFNE) {
        uint8_t data = USART3->RDR;
        uint8_t next = (uint8_t)(rx_head + 1);
        if (next != rx_tail) {
            rx[rx_head] = data;
            rx_head = next;
        }
    }
}
int serial_get(void) {
    if (rx_head == rx_tail)
        return -1;
    uint8_t b = rx[rx_tail];
    ++rx_tail;
    return b;
}
void serial_put(const char *p) {
    while (*p) {
        while (!(USART3->ISR & USART_ISR_TXE_TXFNF)) {
        }
        USART3->TDR = (uint8_t)*p++;
    }
}
void DMA1_Stream0_IRQHandler(void) {
    HAL_DMA_IRQHandler(&dma);
}
void ADC_IRQHandler(void) {
    HAL_ADC_IRQHandler(&adc[0]);
    HAL_ADC_IRQHandler(&adc[1]);
}
void HAL_ADC_ConvHalfCpltCallback(ADC_HandleTypeDef *h) {
    (void)h;
    TIM2->CR1 = 0;
    observed_cycles = DWT->CYCCNT - acquisition_start;
    __DMB();
    block_ready = 1;
}
void HAL_ADC_ErrorCallback(ADC_HandleTypeDef *h) {
    (void)h;
    TIM2->CR1 = 0;
    block_ready = -1;
}
static int configured = -1, needs_reset;
static int configure_adc(int fast) {
    if (configured == fast)
        return 1;
    configured = -1;
    for (unsigned i = 0; i < 2; i++) {
        ADC_HandleTypeDef *h = &adc[i];
        h->Instance = i ? ADC2 : ADC1;
        const int modern = HAL_GetREVID() > REV_ID_Y;
        h->Init.ClockPrescaler = modern ? (fast ? ADC_CLOCK_ASYNC_DIV1 : ADC_CLOCK_ASYNC_DIV2)
                                        : (fast ? ADC_CLOCK_ASYNC_DIV2 : ADC_CLOCK_ASYNC_DIV4);
        h->Init.Resolution = fast ? ADC_RESOLUTION_10B : ADC_RESOLUTION_12B;
        h->Init.ScanConvMode = ADC_SCAN_DISABLE;
        h->Init.EOCSelection = ADC_EOC_SINGLE_CONV;
        h->Init.NbrOfConversion = 1;
        h->Init.ExternalTrigConv = i ? ADC_SOFTWARE_START : ADC_EXTERNALTRIG_T2_TRGO;
        h->Init.ExternalTrigConvEdge =
            i ? ADC_EXTERNALTRIGCONVEDGE_NONE : ADC_EXTERNALTRIGCONVEDGE_RISING;
        h->Init.ConversionDataManagement = i ? ADC_CONVERSIONDATA_DR : ADC_CONVERSIONDATA_DMA_CIRCULAR;
        h->Init.Overrun = ADC_OVR_DATA_PRESERVED;
        if (HAL_ADC_Init(h) != HAL_OK)
            return 0;
        ADC_ChannelConfTypeDef c = {0};
        c.Channel = i ? ADC_CHANNEL_5 : ADC_CHANNEL_3;
        c.Rank = ADC_REGULAR_RANK_1;
        c.SamplingTime = ADC_SAMPLETIME_2CYCLES_5;
        c.SingleDiff = ADC_SINGLE_ENDED;
        if (HAL_ADC_ConfigChannel(h, &c) != HAL_OK)
            return 0;
        if (HAL_ADCEx_Calibration_Start(h, ADC_CALIB_OFFSET_LINEARITY, ADC_SINGLE_ENDED) != HAL_OK)
            return 0;
    }
    ADC_MultiModeTypeDef m = {0};
    m.Mode = ADC_DUALMODE_REGSIMULT;
    m.DualModeData = ADC_DUALMODEDATAFORMAT_32_10_BITS;
    m.TwoSamplingDelay = ADC_TWOSAMPLINGDELAY_1CYCLE;
    if (HAL_ADCEx_MultiModeConfigChannel(&adc[0], &m) != HAL_OK)
        return 0;
    __HAL_LINKDMA(&adc[0], DMA_Handle, dma);
    configured = fast;
    return 1;
}
/* A partial HAL setup or timed-out transfer can leave both ADC handles busy.
 * Reset only the scope's ADC pair and DMA stream before trying a lower mode. */
static int recover_capture(void) {
    TIM2->CR1 = 0;
    HAL_NVIC_DisableIRQ(DMA1_Stream0_IRQn);
    HAL_NVIC_DisableIRQ(ADC_IRQn);
    if (dma.State == HAL_DMA_STATE_BUSY)
        (void)HAL_DMA_Abort(&dma);
    (void)HAL_DMA_DeInit(&dma);
    __HAL_RCC_ADC12_FORCE_RESET();
    __DSB();
    __HAL_RCC_ADC12_RELEASE_RESET();
    memset(adc, 0, sizeof(adc));
    configured = -1;
    HAL_NVIC_ClearPendingIRQ(DMA1_Stream0_IRQn);
    HAL_NVIC_ClearPendingIRQ(ADC_IRQn);
    int ok = HAL_DMA_Init(&dma) == HAL_OK;
    HAL_NVIC_EnableIRQ(DMA1_Stream0_IRQn);
    HAL_NVIC_EnableIRQ(ADC_IRQn);
    return ok;
}
int capture(CaptureMode mode, FrameInfo *f) {
    memset(f, 0, sizeof(*f));
    if (needs_reset && !recover_capture()) {
        f->flags = FRAME_DMA;
        return 0;
    }
    needs_reset = 1;
    unsigned divisor = mode == FAST             ? 60u
                       : mode == NORMAL         ? 128u
                       : mode == RELAXED_NORMAL ? 160u
                                                : 3000u;
    f->fs = (HAL_RCC_GetPCLK1Freq() * 2) / divisor;
    f->bits = mode == FAST ? 10 : 12;
    f->range[0] = read_range(0);
    f->range[1] = read_range(1);
    if (!configure_adc(mode == FAST)) {
        f->flags = FRAME_DMA;
        return 0;
    }
    TIM2->CR1 = 0;
    TIM2->CR2 = 0;
    TIM2->PSC = 0;
    TIM2->ARR = divisor - 1;
    TIM2->EGR = TIM_EGR_UG;
    TIM2->SR = 0;
    TIM2->CR2 = 2u << TIM_CR2_MMS_Pos;
    block_ready = 0;
    observed_cycles = 0;
    if (HAL_ADCEx_MultiModeStart_DMA(&adc[0], pairs, 2 * SAMPLES) != HAL_OK) {
        f->flags = FRAME_DMA;
        return 0;
    }
    f->sequence = ++sequence;
    f->tick = HAL_GetTick();
    acquisition_start = DWT->CYCCNT;
    TIM2->CR1 = TIM_CR1_CEN;
    while (!block_ready && HAL_GetTick() - f->tick < 400) {
    }
    TIM2->CR1 = 0;
    if (!block_ready)
        f->flags |= FRAME_TIMEOUT;
    if (block_ready < 0 || dma.ErrorCode != HAL_DMA_ERROR_NONE)
        f->flags |= FRAME_DMA;
    if ((ADC1->ISR | ADC2->ISR) & ADC_ISR_OVR ||
        (adc[0].ErrorCode | adc[1].ErrorCode) & HAL_ADC_ERROR_OVR)
        f->flags |= FRAME_OVERRUN;
    f->cycles = observed_cycles;
    uint32_t wanted = (SystemCoreClock / f->fs) * SAMPLES;
    if (observed_cycles < wanted - wanted / 25 || observed_cycles > wanted + wanted / 25)
        f->flags |= FRAME_RATE;
    if (HAL_ADCEx_MultiModeStop_DMA(&adc[0]) != HAL_OK)
        f->flags |= FRAME_DMA;
    if (read_range(0) != f->range[0] || read_range(1) != f->range[1])
        f->flags |= FRAME_RANGE;
    needs_reset = (f->flags & ~FRAME_RANGE) != 0;
    return !f->flags;
}
