#include "board.h"
#include "cal.h"
#include "dsp.h"
#include <ctype.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <stddef.h>
#include <sys/stat.h>

static float volts[2][SAMPLES];
static FrameInfo frame;
static ScopeReading reading;
static Calibration frame_cal[2];
static uint32_t frame_cal_id;
static int have_frame, held, fft, manual = -1, redraw;
static CaptureMode selected;
static AutoState auto_state;
static const char *const mode_names[] = {"SLOW", "NORMAL", "FAST"};
extern char _ebss, _estack;
void _init(void) {}
void _fini(void) {}
void *_sbrk(ptrdiff_t size) {
    static char *end;
    if (!end)
        end = &_ebss;
    if ((uintptr_t)(end + size) > (uintptr_t)&_estack - 32768 ||
        (uintptr_t)(end + size) < (uintptr_t)&_ebss) {
        errno = ENOMEM;
        return (void *)-1;
    }
    char *old = end;
    end += size;
    return old;
}
/* newlib nano uses these for stdio. There is no filesystem on the board. */
int _getpid(void) {
    return 1;
}
int _kill(int pid, int sig) {
    (void)pid;
    (void)sig;
    errno = ENOSYS;
    return -1;
}
int _close(int fd) {
    (void)fd;
    errno = EBADF;
    return -1;
}
int _lseek(int fd, int off, int whence) {
    (void)fd;
    (void)off;
    (void)whence;
    errno = ESPIPE;
    return -1;
}
int _isatty(int fd) {
    return fd >= 0 && fd <= 2;
}
int _fstat(int fd, struct stat *st) {
    if (!_isatty(fd)) {
        errno = EBADF;
        return -1;
    }
    st->st_mode = S_IFCHR;
    return 0;
}
int _read(int fd, char *data, int len) {
    if (fd != 0) {
        errno = EBADF;
        return -1;
    }
    int used = 0, c;
    while (used < len && (c = serial_get()) >= 0)
        data[used++] = c;
    return used;
}
int _write(int fd, const char *data, int len) {
    if (fd != 1 && fd != 2) {
        errno = EBADF;
        return -1;
    }
    for (int i = 0; i < len; i++) {
        while (!(USART3->ISR & USART_ISR_TXE_TXFNF)) {
        }
        USART3->TDR = (unsigned char)data[i];
    }
    return len;
}
static void putline(const char *p) {
    serial_put(p);
    serial_put("\r\n");
}

float probe_hz(const FrameInfo *probe) {
    unsigned mask = (1u << probe->bits) - 1, lo = mask, hi = 0;
    for (unsigned i = 0; i < SAMPLES; i++) {
        unsigned x = raw_samples[i] & mask;
        if (x < lo)
            lo = x;
        if (x > hi)
            hi = x;
    }
    if (hi - lo < 5)
        return 0;
    unsigned bottom = lo + 3 * (hi - lo) / 8, top = lo + 5 * (hi - lo) / 8, first = 0, last = 0,
             edges = 0;
    int armed = 0;
    for (unsigned i = 0; i < SAMPLES; i++) {
        unsigned x = raw_samples[i] & mask;
        if (x <= bottom)
            armed = 1;
        else if (armed && x >= top) {
            if (!edges)
                first = i;
            last = i;
            edges++;
            armed = 0;
        }
    }
    return edges > 2 ? (float)(edges - 1) * probe->fs / (last - first) : 0;
}
static int acquire_frame(void) {
    int ok;
    if (manual < 0) {
        ok = auto_capture(&auto_state, HAL_GetTick(), &frame, &selected);
    } else {
        selected = (CaptureMode)manual;
        ok = capture(selected, &frame);
    }
    if (!ok)
        return 0;
    const uint32_t full = (1u << frame.bits) - 1;
    for (unsigned ch = 0; ch < 2; ch++) {
        Calibration k = cal_get(ch, frame.range[ch], frame.bits);
        frame_cal[ch] = k;
        for (unsigned i = 0; i < SAMPLES; i++) {
            unsigned code = (raw_samples[i] >> (16 * ch)) & full;
            if (code <= 1 || code >= full - 1)
                frame.flags |= ch ? FRAME_CLIP_CH2 : FRAME_CLIP_CH1;
            volts[ch][i] = (code * k.slope_uv + k.intercept_uv) * .000001f;
        }
    }
    frame_cal_id = cal_version();
    return 1;
}
static void analyze(void) {
    scope_analyze(volts[0], volts[1], SAMPLES, (float)frame.fs, &reading, fft);
    if (frame.flags & FRAME_BAND_UNKNOWN) {
        memset(&reading, 0, sizeof(reading));
        reading.phase = reading.duty = NAN;
        reading.peak_hz[0] = reading.peak_hz[1] = reading.peak_mag[0] = reading.peak_mag[1] = NAN;
        return;
    }
    if (frame.flags & FRAME_CLIP_CH1) {
        reading.valid = 0;
        reading.duty = reading.phase = NAN;
        reading.peak_hz[0] = reading.peak_hz[1] = reading.peak_mag[0] = reading.peak_mag[1] = NAN;
    }
    if ((frame.flags & FRAME_CLIP_CH2) || frame.range[0] != frame.range[1])
        reading.phase = NAN;
}
static void dump(void) {
    if (!have_frame) {
        putline("ERR NO FRAME");
        return;
    }
    char buf[640], time_us[24];
    if (frame.tick)
        snprintf(time_us, sizeof(time_us), "%lu000", frame.tick);
    else
        strcpy(time_us, "0");
    snprintf(buf, sizeof(buf),
             "BEGIN {\"seq\":%lu,\"board_id\":\"%08lX%08lX%08lX\",\"config_id\":%d,\"t0_us\":%s,"
             "\"fs_Hz\":%lu,\"fs_source\":\"TIM2_%s\",\"bits\":%lu,\"N_pairs\":%d,"
             "\"range\":[%lu,%lu],\"cal_id\":%lu,\"calibrated\":[%lu,%lu],"
             "\"slope_uv_per_code\":[%.6f,%.6f],\"intercept_uv\":[%.3f,%.3f],"
             "\"flags\":%lu,\"fast_error\":%lu,\"cpu_hz\":%lu,\"sample_cycles\":%lu}",
             frame.sequence, HAL_GetUIDw0(), HAL_GetUIDw1(), HAL_GetUIDw2(), selected, time_us, frame.fs,
             clock_source, frame.bits, SAMPLES, frame.range[0], frame.range[1], frame_cal_id,
             frame_cal[0].measured, frame_cal[1].measured, (double)frame_cal[0].slope_uv,
             (double)frame_cal[1].slope_uv, (double)frame_cal[0].intercept_uv,
             (double)frame_cal[1].intercept_uv, frame.flags, frame.fast_error, SystemCoreClock,
             frame.cycles);
    putline(buf);
    putline("i,ch1_code,ch2_code");
    unsigned mask = (1u << frame.bits) - 1;
    for (unsigned i = 0; i < SAMPLES; i++) {
        snprintf(buf, sizeof(buf), "%u,%u,%u", i, (unsigned)(raw_samples[i] & mask),
                 (unsigned)((raw_samples[i] >> 16) & mask));
        putline(buf);
    }
    putline("END");
}
static void command(char *line) {
    char out[240];
    if (!strcmp(line, "DUMP")) {
        dump();
        return;
    }
    if (!strcmp(line, "INFO")) {
        snprintf(out, sizeof(out),
                 "E2SCOPE 1.0 UID=%08lX%08lX%08lX REV=%04lX CLOCK=%s CPU=%lu MODE=%s BITS=%lu FLAGS=%lu "
                 "FASTERR=%lu CAL=%lu PENDING=%d LCD_ERRORS=%lu",
                 HAL_GetUIDw0(), HAL_GetUIDw1(), HAL_GetUIDw2(), HAL_GetREVID(), clock_source,
                 SystemCoreClock, manual < 0 ? "AUTO" : mode_names[manual], frame.bits, frame.flags,
                 frame.fast_error, cal_version(), cal_pending(), lcd_errors());
        putline(out);
        return;
    }
    if (!strcmp(line, "CALSEE")) {
        for (unsigned ch = 0; ch < 2; ch++)
            for (unsigned r = 0; r < 2; r++)
                for (unsigned bits = 10; bits <= 12; bits += 2) {
                    Calibration k = cal_get(ch, r, bits);
                    snprintf(out, sizeof(out), "CAL %u %u %u %.6f %.3f %s", ch + 1, r, bits,
                             (double)k.slope_uv, (double)k.intercept_uv,
                             k.measured ? "MEASURED" : "NOMINAL");
                    putline(out);
                }
        putline("END");
        return;
    }
    if (!strncmp(line, "CAL ", 4)) {
        char *p = line + 4, *end = p;
        float v[5];
        for (int i = 0; i < 5; i++) {
            while (*p == ' ')
                p++;
            v[i] = strtof(p, &end);
            if (end == p || !isfinite(v[i])) {
                putline("ERR CAL ARGS");
                return;
            }
            p = end;
        }
        while (*p == ' ')
            p++;
        if (*p || !(v[0] == 1 || v[0] == 2) || !(v[1] == 0 || v[1] == 1) ||
            !(v[2] == 10 || v[2] == 12) ||
            !cal_set((unsigned)v[0] - 1, (unsigned)v[1], (unsigned)v[2], v[3], v[4]))
            putline("ERR CAL VALUE");
        else
            putline("OK RAM USE SAVE");
        return;
    }
    if (!strcmp(line, "SAVE")) {
        putline(cal_save() ? "OK SAVED" : "ERR FLASH");
        return;
    }
    if (!strcmp(line, "AUTO")) {
        manual = -1;
        held = 0;
        putline("OK AUTO");
        return;
    }
    for (int i = 0; i < 3; i++)
        if (!strcmp(line, mode_names[i])) {
            manual = i;
            held = 0;
            putline("OK MODE");
            return;
        }
    putline("ERR COMMAND");
}
static void console(void) {
    static char buffer[100];
    static unsigned used;
    static int overflow;
    for (int c; (c = serial_get()) >= 0;) {
        if (c == '\n' || c == '\r') {
            if (overflow)
                putline("ERR TOO LONG");
            else if (used) {
                buffer[used] = 0;
                command(buffer);
            }
            used = 0;
            overflow = 0;
        } else if (c >= 32 && c < 127) {
            if (used < sizeof(buffer) - 1)
                buffer[used++] = (char)toupper((unsigned char)c);
            else
                overflow = 1;
        }
    }
}
int main(void) {
    if (!board_start()) {
        __HAL_RCC_GPIOB_CLK_ENABLE();
        MODIFY_REG(GPIOB->MODER, 3, 1);
        for (;;) {
            GPIOB->ODR ^= 1;
            for (volatile unsigned i = 0; i < 1000000; i++) {
            }
        }
    }
    serial_start();
    lcd_start();
    cal_load();
    putline("E2SCOPE READY. INFO OR DUMP");
    lcd_status("AUTO ACQUIRE");
    for (;;) {
        console();
        unsigned e = take_keys();
        if ((e & 1) && have_frame) {
            held = !held;
            redraw = 1;
        }
        if (e & 2) {
            fft = !fft;
            redraw = 1;
        }
        if (e & 4) {
            manual = -1;
            held = 0;
            redraw = 1;
        }
        if (!held) {
            have_frame = acquire_frame();
            if (!have_frame) {
                char s[64];
                snprintf(s, sizeof(s), "ACQ ERR %lu FAST %lu / INFO", frame.flags, frame.fast_error);
                lcd_status(s);
                HAL_Delay(60);
                continue;
            }
            redraw = 1;
        }
        if (redraw && have_frame) {
            analyze();
            lcd_frame(&frame, &reading, fft, held, frame_cal[0].measured && frame_cal[1].measured);
            redraw = 0;
        }
        if (held)
            HAL_Delay(3);
    }
}
