/* Native fault-injection test of production selection logic. No hardware score is implied. */
#include "../sampling.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static int errors[4], calls[4];
static float frequencies[4];
static CaptureMode last;
int capture(CaptureMode mode, FrameInfo *f) {
    last = mode;
    calls[mode]++;
    memset(f, 0, sizeof(*f));
    f->flags = (uint32_t)errors[mode];
    return errors[mode] == 0;
}
float probe_hz(const FrameInfo *f) {
    (void)f;
    return frequencies[last];
}
int main(void) {
    AutoState state = {0};
    FrameInfo frame;
    CaptureMode output;
    errors[FAST] = FRAME_RATE;
    frequencies[NORMAL] = 200;
    frequencies[SLOW] = 200;
    assert(auto_capture(&state, 10, &frame, &output) && output == SLOW && frame.flags == 0 &&
           frame.fast_error == FRAME_RATE);
    frequencies[NORMAL] = 50000;
    assert(auto_capture(&state, 100, &frame, &output) && output == NORMAL && !frame.flags &&
           calls[FAST] == 1);
    frequencies[NORMAL] = 500000;
    assert(auto_capture(&state, 110, &frame, &output) && output == NORMAL &&
           (frame.flags & FRAME_BAND_UNKNOWN));
    frequencies[NORMAL] = 0;
    frequencies[SLOW] = 4900;
    assert(auto_capture(&state, 120, &frame, &output) && (frame.flags & FRAME_BAND_UNKNOWN));
    frequencies[NORMAL] = 1000;
    frequencies[SLOW] = 700;
    assert(auto_capture(&state, 130, &frame, &output) && (frame.flags & FRAME_BAND_UNKNOWN));
    errors[NORMAL] = FRAME_DMA;
    frequencies[RELAXED_NORMAL] = 10000;
    assert(auto_capture(&state, 140, &frame, &output) && !frame.flags && last == RELAXED_NORMAL);
    errors[RELAXED_NORMAL] = FRAME_TIMEOUT;
    assert(!auto_capture(&state, 150, &frame, &output) && frame.flags == FRAME_TIMEOUT &&
           calls[FAST] == 1);
    errors[FAST] = 0;
    frequencies[FAST] = 500000;
    assert(auto_capture(&state, 2110, &frame, &output) && output == FAST && !frame.fast_error &&
           calls[FAST] == 2);
    errors[NORMAL] = 0;
    frequencies[FAST] = 10000;
    assert(auto_capture(&state, 2500, &frame, &output) && output == NORMAL && !frame.flags);
    puts("9 AUTO fault/recovery scenarios passed");
    return 0;
}
