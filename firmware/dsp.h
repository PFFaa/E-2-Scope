#ifndef SCOPE_DSP_H
#define SCOPE_DSP_H
#define DSP_POINTS 256
typedef struct {
    float hz, vpp, dc, rms, duty, phase;
    float peak_hz[2], peak_mag[2];
    float trace[DSP_POINTS], spectrum[128];
    int kind, valid, triggered, periods;
    float trace2[DSP_POINTS]; /* CH2 on the CH1 trigger and time axis */
} ScopeReading;
/* Voltages at the input connector. trace is a triggered time record in volts.
 * phase and duty are NAN if unavailable. spectrum is a linear display envelope.
 * This routine uses shared FFT scratch memory; call only from the foreground. */
void scope_analyze(const float *ch1, const float *ch2, int n, float fs,
                   ScopeReading *out, int want_fft);
#endif
