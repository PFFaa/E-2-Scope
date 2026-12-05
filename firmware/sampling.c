#include "sampling.h"
#include <math.h>

/* Keep the working modes available between retries of a faulty clock/DMA mode. */
static int normal_probe(AutoState *s, uint32_t now, FrameInfo *f) {
    if (!s->normal_error || (uint32_t)(now - s->normal_failed_at) >= 2000) {
        if (capture(NORMAL, f)) {
            s->normal_error = 0;
            return 1;
        }
        s->normal_error = f->flags;
        s->normal_failed_at = now;
    }
    /* At 1.20 MHz the 600 kHz Nyquist limit still covers the declared input band. */
    return capture(RELAXED_NORMAL, f);
}
int auto_capture(AutoState *s, uint32_t now, FrameInfo *f, CaptureMode *published) {
    int fast_ok = 0;
    if (!s->fast_error || (uint32_t)(now - s->fast_failed_at) >= 2000) {
        fast_ok = capture(FAST, f);
        if (fast_ok)
            s->fast_error = 0;
        else {
            s->fast_error = f->flags;
            s->fast_failed_at = now;
        }
    }
    float hint;
    if (fast_ok) {
        hint = probe_hz(f);
        if (hint > 75000) {
            *published = FAST;
            return 1;
        }
        if (hint > 4500) {
            *published = NORMAL;
            if (normal_probe(s, now, f))
                return 1;
            /* Mid-band can still use the already proven high-speed mode. */
            *published = FAST;
            return capture(FAST, f);
        }
    } else {
        *published = NORMAL;
        if (!normal_probe(s, now, f)) {
            f->fast_error = s->fast_error;
            return 0;
        }
        hint = probe_hz(f);
        f->fast_error = s->fast_error;
        /* Keep raw words for fault analysis. Suppress all numeric results above
           the basic range when the high-speed verification path is unavailable. */
        if (hint > 52000) {
            f->flags |= FRAME_BAND_UNKNOWN;
            return 1;
        }
        if (hint > 4500)
            return 1;
    }
    *published = SLOW;
    int ok = capture(SLOW, f);
    f->fast_error = s->fast_error;
    if (ok && s->fast_error) {
        float low = probe_hz(f);
        /* On a short NORMAL window 100–500 Hz may provide fewer than 3 edges.
           A much faster slow-frame signal contradicts that observation. */
        if ((hint > 0 && (low <= 0 || fabsf(low - hint) > fmaxf(10, .08f * hint))) ||
            (hint <= 0 && low > 900))
            f->flags |= FRAME_BAND_UNKNOWN;
    }
    return ok;
}
