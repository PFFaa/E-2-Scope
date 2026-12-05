#ifndef E2_SAMPLING_H
#define E2_SAMPLING_H
#include <stdint.h>
#define SAMPLES 8192
typedef enum { SLOW, NORMAL, FAST, RELAXED_NORMAL } CaptureMode;
typedef struct {
    uint32_t sequence, fs, bits, cycles, range[2], flags, tick, fast_error;
} FrameInfo;
enum {
    FRAME_OVERRUN = 1,
    FRAME_DMA = 2,
    FRAME_TIMEOUT = 4,
    FRAME_RANGE = 8,
    FRAME_CLIP_CH1 = 16,
    FRAME_CLIP_CH2 = 32,
    FRAME_RATE = 64,
    FRAME_BAND_UNKNOWN = 128
};
typedef struct {
    uint32_t fast_error, fast_failed_at, normal_error, normal_failed_at;
} AutoState;
int capture(CaptureMode mode, FrameInfo *frame);
float probe_hz(const FrameInfo *frame);
int auto_capture(AutoState *state, uint32_t now, FrameInfo *frame, CaptureMode *published);
#endif
