#include "board.h"
#include "dsp.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum {
    W = 320,
    H = 240,
    INK = 0xffff,
    GRID = 0x2986,
    CYAN = 0x2fff,
    YELLOW = 0xff20,
    DARK = 0x0822,
    ORANGE = 0xfc60
};
static uint8_t image[W * H * 2];
static const uint8_t font[][5] = {
    {62, 81, 73, 69, 62},  {0, 66, 127, 64, 0},   {66, 97, 81, 73, 70},   {33, 65, 69, 75, 49},
    {24, 20, 18, 127, 16}, {39, 69, 69, 69, 57},  {60, 74, 73, 73, 48},   {1, 113, 9, 5, 3},
    {54, 73, 73, 73, 54},  {6, 73, 73, 41, 30},   {126, 17, 17, 17, 126}, {127, 73, 73, 73, 54},
    {62, 65, 65, 65, 34},  {127, 65, 65, 34, 28}, {127, 73, 73, 73, 65},  {127, 9, 9, 9, 1},
    {62, 65, 73, 73, 122}, {127, 8, 8, 8, 127},   {0, 65, 127, 65, 0},    {32, 64, 65, 63, 1},
    {127, 8, 20, 34, 65},  {127, 64, 64, 64, 64}, {127, 2, 12, 2, 127},   {127, 4, 8, 16, 127},
    {62, 65, 65, 65, 62},  {127, 9, 9, 9, 6},     {62, 65, 81, 33, 94},   {127, 9, 25, 41, 70},
    {70, 73, 73, 73, 49},  {1, 1, 127, 1, 1},     {63, 64, 64, 64, 63},   {31, 32, 64, 32, 31},
    {63, 64, 56, 64, 63},  {99, 20, 8, 20, 99},   {7, 8, 112, 8, 7},      {97, 81, 73, 69, 67},
    {0, 96, 96, 0, 0},     {8, 8, 8, 8, 8},       {32, 16, 8, 4, 2},      {0, 54, 54, 0, 0},
    {99, 19, 8, 100, 99},  {8, 8, 62, 8, 8}};
static void pixel(int x, int y, unsigned c) {
    if ((unsigned)x >= W || (unsigned)y >= H)
        return;
    int off = 2 * (W * y + x);
    image[off] = c >> 8;
    image[off + 1] = c;
}
static void line(int x, int y, int xx, int yy, unsigned c) {
    int dx = abs(xx - x), sx = x < xx ? 1 : -1, dy = -abs(yy - y), sy = y < yy ? 1 : -1, err = dx + dy;
    for (;;) {
        pixel(x, y, c);
        if (x == xx && y == yy)
            break;
        int e = 2 * err;
        if (e >= dy) {
            err += dy;
            x += sx;
        }
        if (e <= dx) {
            err += dx;
            y += sy;
        }
    }
}
static void txt(int x, int y, const char *s, unsigned c, int size) {
    for (; *s && x < W; s++, x += 6 * size) {
        int k = -1;
        if (*s >= '0' && *s <= '9')
            k = *s - '0';
        else if (*s >= 'A' && *s <= 'Z')
            k = *s - 'A' + 10;
        else {
            const char *special = ".-/:%+";
            const char *p = strchr(special, *s);
            if (p)
                k = 36 + (int)(p - special);
        }
        if (k < 0)
            continue;
        for (int i = 0; i < 5; i++)
            for (int j = 0; j < 7; j++)
                if (font[k][i] & (1 << j))
                    for (int a = 0; a < size; a++)
                        for (int b = 0; b < size; b++)
                            pixel(x + i * size + a, y + j * size + b, c);
    }
}
static uint32_t spi_errors, last_spi_error;
uint32_t lcd_errors(void) {
    return spi_errors;
}
static int transfer(const uint8_t *data, unsigned len) {
    if (spi_errors && HAL_GetTick() - last_spi_error < 400)
        return 0;
    if (!len)
        return 1;
    uint32_t start = HAL_GetTick();
    SPI1->IFCR = SPI_IFCR_EOTC | SPI_IFCR_TXTFC;
    SPI1->CR2 = len;
    SPI1->CR1 |= SPI_CR1_SPE;
    SPI1->CR1 |= SPI_CR1_CSTART;
    for (unsigned i = 0; i < len; i++) {
        while (!(SPI1->SR & SPI_SR_TXP))
            if (HAL_GetTick() - start > 200)
                goto fail;
        *(volatile uint8_t *)&SPI1->TXDR = data[i];
    }
    while (!(SPI1->SR & SPI_SR_EOT))
        if (HAL_GetTick() - start > 200)
            goto fail;
    SPI1->CR1 &= ~SPI_CR1_SPE;
    return 1;
fail:
    spi_errors++;
    last_spi_error = HAL_GetTick();
    SPI1->CR1 &= ~SPI_CR1_SPE;
    return 0;
}
static void command(uint8_t cmd, const uint8_t *data, unsigned n) {
    GPIOD->BSRR = 1u << (14 + 16);
    GPIOD->BSRR = 1u << (15 + 16);
    int ok = transfer(&cmd, 1);
    GPIOD->BSRR = 1u << 15;
    if (ok && n)
        transfer(data, n);
    GPIOD->BSRR = 1u << 14;
}
#define CMD(c, ...)                                                                                     \
    do {                                                                                                \
        const uint8_t p[] = {__VA_ARGS__};                                                              \
        command(c, p, sizeof(p));                                                                       \
    } while (0)
void lcd_start(void) {
    __HAL_RCC_SPI1_CLK_ENABLE();
    SPI1->CR1 = SPI_CR1_SSI;
    SPI1->CFG1 = 7u | (2u << SPI_CFG1_MBR_Pos); /* PLL1Q 96 MHz / 8 */
    SPI1->CFG2 = SPI_CFG2_MASTER | SPI_CFG2_SSM | SPI_CFG2_COMM_0 | SPI_CFG2_AFCNTR;
    GPIOF->BSRR = 1u << (3 + 16);
    HAL_Delay(20);
    GPIOF->BSRR = 1u << 3;
    HAL_Delay(125);
    command(1, 0, 0);
    HAL_Delay(125);
    CMD(0xcf, 0x00, 0xc1, 0x30);
    CMD(0xed, 0x64, 0x03, 0x12, 0x81);
    CMD(0xe8, 0x85, 0x00, 0x78);
    CMD(0xcb, 0x39, 0x2c, 0x00, 0x34, 0x02);
    CMD(0xf7, 0x20);
    CMD(0xea, 0x00, 0x00);
    CMD(0xc0, 0x23);
    CMD(0xc1, 0x10);
    CMD(0xc5, 0x3e, 0x28);
    CMD(0xc7, 0x86);
    CMD(0x36, 0x28);
    CMD(0x3a, 0x55);
    CMD(0xb1, 0x00, 0x18);
    CMD(0xb6, 0x08, 0x82, 0x27);
    CMD(0xf2, 0x00);
    command(0x11, 0, 0);
    HAL_Delay(120);
    command(0x29, 0, 0);
    GPIOG->BSRR = 1u << 12;
}
static void send_image(void) {
    CMD(0x2a, 0, 0, 1, 0x3f);
    CMD(0x2b, 0, 0, 0, 0xef);
    uint8_t mem = 0x2c;
    GPIOD->BSRR = (1u << (14 + 16)) | (1u << (15 + 16));
    transfer(&mem, 1);
    GPIOD->BSRR = 1u << 15;
    for (unsigned off = 0; off < sizeof(image); off += 38400)
        if (!transfer(image + off, 38400))
            break;
    GPIOD->BSRR = 1u << 14;
}
void lcd_status(const char *s) {
    memset(image, 0, sizeof(image));
    txt(4, 24, "E2 SCOPE", CYAN, 2);
    txt(4, 55, s, INK, 1);
    send_image();
}
static void fixed(char *out, int len, float x, int digits) {
    if (!isfinite(x) || fabsf(x) > 1500000) {
        snprintf(out, len, "--");
        return;
    }
    int scale = digits == 3 ? 1000 : digits == 2 ? 100 : digits ? 10 : 1;
    long a = lroundf(fabsf(x) * scale);
    if (digits)
        snprintf(out, len, "%s%ld.%0*ld", x < 0 ? "-" : "", a / scale, digits, a % scale);
    else
        snprintf(out, len, "%s%ld", x < 0 ? "-" : "", a);
}
static float nice(float v) {
    static const float steps[] = {.001, .002, .005, .01, .02, .05, .1, .2, .5, 1, 2, 5, 10};
    for (unsigned i = 0; i < sizeof(steps) / sizeof(*steps); i++)
        if (steps[i] >= v)
            return steps[i];
    return 10;
}
static int ordinate(float v, float center, float div) {
    float y = 93 - (v - center) * 21 / div;
    return y < 30 ? 30 : y > 156 ? 156 : (int)y;
}
void lcd_frame(const FrameInfo *f, const void *result, int fft, int held, int calibrated) {
    const ScopeReading *r = result;
    char row[72], a[24], b[24], c[24];
    memset(image, 0, sizeof(image));
    snprintf(row, sizeof(row), "%s %s %s CH1:%s CH2:%s %s", held ? "HOLD" : "RUN", fft ? "FFT" : "TIME",
             r->triggered ? "LOCK" : "WAIT", f->range[0] ? "SM" : "W", f->range[1] ? "SM" : "W",
             calibrated ? "CAL" : "NOMINAL");
    txt(3, 4, row, INK, 1);
    for (int x = 1; x <= 318; x += 32)
        line(x, 29, x, 156, GRID);
    for (int y = 30; y <= 156; y += 21)
        line(1, y, 318, y, GRID);
    if (fft) {
        float peak = .00001f;
        for (int k = 0; k < 128; k++)
            peak = fmaxf(peak, r->spectrum[k]);
        for (int k = 0; k < 128; k++) {
            int y = 155 - (int)(122 * r->spectrum[k] / peak);
            line(1 + k * 317 / 127, 155, 1 + k * 317 / 127, y, CYAN);
        }
        fixed(a, sizeof(a), f->fs / 2000.f, 2);
        fixed(b, sizeof(b), peak, 3);
        snprintf(row, sizeof(row), "0 TO %s KHZ  TOP %s V PEAK", a, b);
        txt(3, 18, row, INK, 1);
        fixed(a, sizeof(a), r->peak_hz[0], 0);
        fixed(b, sizeof(b), r->peak_hz[1], 0);
        snprintf(row, sizeof(row), "F1 %s HZ   F2 %s HZ", a, b);
        txt(3, 166, row, CYAN, 1);
        fixed(a, sizeof(a), r->peak_mag[0], 3);
        fixed(b, sizeof(b), r->peak_mag[1], 3);
        fixed(c, sizeof(c), r->peak_mag[0] > 0 ? r->peak_mag[1] / r->peak_mag[0] : NAN, 3);
        snprintf(row, sizeof(row), "A1 %s V  A2 %s V  RATIO %s", a, b, c);
        txt(3, 184, row, YELLOW, 1);
    } else {
        float hi = r->trace[0], lo = hi;
        for (int i = 0; i < DSP_POINTS; i++) {
            hi = fmaxf(hi, fmaxf(r->trace[i], r->trace2[i]));
            lo = fminf(lo, fminf(r->trace[i], r->trace2[i]));
        }
        float center = (hi + lo) / 2, div = nice((hi - lo) / 5.6f);
        for (int ch = 0; r->triggered && ch < 2; ch++) {
            const float *v = ch ? r->trace2 : r->trace;
            for (int i = 1; i < DSP_POINTS; i++)
                line(1 + (i - 1) * 317 / 255, ordinate(v[i - 1], center, div), 1 + i * 317 / 255,
                     ordinate(v[i], center, div), ch ? YELLOW : CYAN);
        }
        fixed(a, sizeof(a), r->hz > 0 ? 1e6f * r->periods / r->hz / 10 : NAN, 2);
        fixed(b, sizeof(b), div, 3);
        snprintf(row, sizeof(row), "%s US/DIV   %s V/DIV", a, b);
        txt(3, 18, row, INK, 1);
        const char *shape[] = {"UNKNOWN", "SINE", "SQUARE", "TRIANGLE"};
        fixed(a, sizeof(a), r->valid ? r->hz : NAN, 1);
        fixed(b, sizeof(b), r->valid ? r->vpp : NAN, 3);
        snprintf(row, sizeof(row), "%s  %s HZ  %s VPP", shape[r->kind >= 0 && r->kind < 4 ? r->kind : 0],
                 a, b);
        txt(3, 164, row, CYAN, 1);
        fixed(a, sizeof(a), r->valid ? r->dc : NAN, 3);
        fixed(b, sizeof(b), r->valid ? r->rms : NAN, 3);
        snprintf(row, sizeof(row), "DC %s V   RMS %s V", a, b);
        txt(3, 180, row, INK, 1);
        fixed(a, sizeof(a), r->duty, 2);
        fixed(b, sizeof(b), r->phase, 2);
        snprintf(row, sizeof(row), "DUTY %s %%   PHASE %s DEG", a, b);
        txt(3, 196, row, YELLOW, 1);
    }
    snprintf(row, sizeof(row), "%lu KS/S  %lu BIT  FLAGS %lu  %s", (unsigned long)f->fs / 1000,
             (unsigned long)f->bits, (unsigned long)f->flags, clock_source);
    if (f->fast_error) {
        char alert[48];
        snprintf(alert, sizeof(alert), "%s / FAST ERR %lu",
                 f->flags & FRAME_BAND_UNKNOWN ? "BAND UNVERIFIED" : "BASE BAND ONLY",
                 (unsigned long)f->fast_error);
        txt(3, 207, alert, ORANGE, 1);
    }
    txt(3, 219, row, f->flags ? ORANGE : INK, 1);
    send_image();
}
