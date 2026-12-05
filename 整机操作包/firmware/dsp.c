#include "dsp.h"
#include <math.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define TAU 6.2831853071795864769f
#define FFT_MAX 4096
#define HIST_SIZE 128

typedef struct { float c, s, offset; } Tone;
static float real_bin[FFT_MAX], imag_bin[FFT_MAX];

/* Solve x = offset + c*cos(wt) + s*sin(wt). Centering both basis functions
   keeps an incomplete last cycle or a signal offset from leaking into phase. */
static Tone fit_tone(const float *x, int n, float angle) {
    float step_c = cosf(angle), step_s = sinf(angle), c = 1, s = 0;
    double sx = 0, sc = 0, ss = 0, cc = 0, cs = 0, sn = 0, xc = 0, xs = 0;
    for (int i = 0; i < n; i++) {
        if ((i & 255) == 0) { c = cosf(angle*i); s = sinf(angle*i); }
        const float v = x[i];
        sx += v; sc += c; ss += s; cc += c*c; cs += c*s; sn += s*s;
        xc += v*c; xs += v*s;
        float next = c*step_c - s*step_s;
        s = s*step_c + c*step_s; c = next;
    }
    cc -= sc*sc/n; cs -= sc*ss/n; sn -= ss*ss/n;
    xc -= sx*sc/n; xs -= sx*ss/n;
    double determinant = cc*sn - cs*cs;
    Tone t = { 0, 0, (float)(sx/n) };
    if (determinant > 1e-8) {
        t.c = (float)((xc*sn-xs*cs)/determinant);
        t.s = (float)((xs*cc-xc*cs)/determinant);
        t.offset = (float)((sx - sc*t.c - ss*t.s)/n);
    }
    return t;
}
static float magnitude(Tone t) { return hypotf(t.c,t.s); }

static void transform(int n) {
    for (int i = 1, j = 0; i < n; ++i) {
        int k = n >> 1;
        for (; j & k; k >>= 1) j ^= k;
        j ^= k;
        if (i < j) {
            float t = real_bin[i]; real_bin[i] = real_bin[j]; real_bin[j] = t;
            t = imag_bin[i]; imag_bin[i] = imag_bin[j]; imag_bin[j] = t;
        }
    }
    for (int len = 2; len <= n; len <<= 1) {
        int half = len >> 1;
        for (int j = 0; j < half; j++) {
            float a = -TAU*j/len, c = cosf(a), s = sinf(a);
            for (int i = j; i < n; i += len) {
                int k = i+half;
                float re = c*real_bin[k]-s*imag_bin[k];
                float im = c*imag_bin[k]+s*real_bin[k];
                real_bin[k] = real_bin[i]-re; imag_bin[k] = imag_bin[i]-im;
                real_bin[i] += re; imag_bin[i] += im;
            }
        }
    }
}
static void spectrum(const float *x, int count, float fs, ScopeReading *out) {
    int n = 1;
    while (2*n <= count && 2*n <= FFT_MAX) n *= 2;
    if (n < 32) return;
    x += count-n;
    float mean = 0, weight = 0;
    for (int i = 0; i < n; ++i) mean += x[i]/n;
    for (int i = 0; i < n; ++i) {
        float win = 0.5f-0.5f*cosf(TAU*i/(n-1));
        real_bin[i] = (x[i]-mean)*win; imag_bin[i] = 0; weight += win;
    }
    transform(n);
    int half = n/2;
    for (int k = 0; k <= half; k++) {
        float amp = hypotf(real_bin[k],imag_bin[k])/weight;
        if (k != 0 && k != half) amp *= 2;
        real_bin[k] = amp;
        int pixel = (int)((int64_t)k*127/half);
        out->spectrum[pixel] = fmaxf(out->spectrum[pixel],amp);
    }
    int selected[2] = {-32,-32};
    for (int p = 0; p < 2; p++) {
        float top = 0;
        for (int k = 2; k < half-1; k++) {
            float v = real_bin[k];
            if ((p && abs(k-selected[0]) <= 3) || v <= top || v < real_bin[k-1] || v < real_bin[k+1]) continue;
            selected[p] = k; top = v;
        }
        if (top <= 1e-6f || (p && top < .015f*out->peak_mag[0])) break;
        int k = selected[p];
        float left = logf(fmaxf(1e-12f,real_bin[k-1]));
        float mid = logf(top), right = logf(fmaxf(1e-12f,real_bin[k+1]));
        float denom = left-2*mid+right;
        float frac = denom < -1e-8f ? 0.5f*(left-right)/denom : 0;
        frac = fmaxf(-.5f,fminf(.5f,frac));
        out->peak_hz[p] = fs*(k+frac)/n;
        /* Fit at the interpolated frequency to remove window scalloping. */
        out->peak_mag[p] = magnitude(fit_tone(x,n,TAU*(k+frac)/n));
    }
    if (out->peak_hz[1] > 0 && out->peak_hz[1] < out->peak_hz[0]) {
        float t = out->peak_hz[0]; out->peak_hz[0]=out->peak_hz[1]; out->peak_hz[1]=t;
        t=out->peak_mag[0]; out->peak_mag[0]=out->peak_mag[1]; out->peak_mag[1]=t;
    }
}

/* Fractional midlevel crossings are accepted only after excursion through
   the hysteresis band. Regression on all rising edges estimates the period. */
void scope_analyze(const float *x, const float *y, int n, float fs,
                   ScopeReading *out, int want_fft) {
    memset(out,0,sizeof(*out));
    out->phase = out->duty = NAN;
    if (!x || n < 24 || !(fs > 0)) return;
    float lo = x[0], hi = x[0];
    for (int i = 0; i < n; i++) {
        if (!isfinite(x[i])) return;
        lo = fminf(lo,x[i]); hi = fmaxf(hi,x[i]);
    }
    if (want_fft) spectrum(x,n,fs,out);
    if (hi-lo < .0002f) return;
    unsigned bins[HIST_SIZE] = {0};
    for (int i = 0; i < n; ++i) {
        int j = (int)((x[i]-lo)*(HIST_SIZE-1)/(hi-lo));
        if (j >= HIST_SIZE) j=HIST_SIZE-1;
        ++bins[j];
    }
    int lower = 0, upper = HIST_SIZE-1;
    unsigned skip = (unsigned)n/200, sum = 0;
    while (lower < upper && sum+bins[lower] <= skip) sum += bins[lower++];
    sum = 0;
    while (upper > lower && sum+bins[upper] <= skip) sum += bins[upper--];
    float span=(hi-lo)*(upper-lower)/(HIST_SIZE-1);
    if (span < .0002f) return;
    float floor = lo+(hi-lo)*lower/(HIST_SIZE-1), mid=floor+.5f*span;
    int armed = x[0] < mid-.06f*span, edges=0;
    double sum_t=0, sum_it=0;
    float first=0, last=0, candidate=-1, min_gap=1e30f, max_gap=0;
    for (int i=1;i<n;i++) {
        if (x[i-1] <= mid && x[i] > mid)
            candidate = i-1+(mid-x[i-1])/(x[i]-x[i-1]);
        if (x[i] < mid-.06f*span) { armed=1; candidate=-1; }
        if (armed && candidate >= 0 && x[i] >= mid+.06f*span) {
            if (!edges) first=candidate;
            else { float gap=candidate-last; min_gap=fminf(min_gap,gap); max_gap=fmaxf(max_gap,gap); }
            last=candidate; sum_t+=last; sum_it+=edges*last; edges++;
            armed=0; candidate=-1;
        }
    }
    if (edges < 3) return;
    double mean_i=(edges-1)*.5;
    float period=(float)((sum_it-mean_i*sum_t)/(edges*((double)edges*edges-1)/12.0));
    if (period < 2.4f || min_gap < .55f*period || max_gap > 1.5f*period) return;
    out->hz=fs/period; out->triggered=1;
    out->periods = last-first >= 2.99f*period ? 3 : 2;
    float display_span=fminf(out->periods*period,n-1-first);
    for (int j=0;j<DSP_POINTS;j++) {
        float t=first+display_span*j/(DSP_POINTS-1); int k=(int)t;
        if (k>=n-1) out->trace[j]=x[n-1];
        else out->trace[j]=x[k]+(t-k)*(x[k+1]-x[k]);
        if (y) out->trace2[j] = k >= n-1 ? y[n-1] : y[k]+(t-k)*(y[k+1]-y[k]);
    }
    int a=(int)ceilf(first), end=(int)ceilf(last), length=end-a;
    if (length < 4) return;
    double total=0, squares=0, bottom_sum=0, top_sum=0;
    int bottom_n=0, top_n=0, high_count=0;
    for(int i=a;i<end;i++){
        float v=x[i]; total+=v; squares+=(double)v*v; high_count+=(v>=mid);
        if(v <= floor+.075f*span){bottom_sum+=v;bottom_n++;}
        if(v >= floor+.925f*span){top_sum+=v;top_n++;}
    }
    out->dc=(float)(total/length); out->rms=(float)sqrt(squares/length);
    float ang=TAU/period;
    Tone fundamental=fit_tone(x,n,ang);
    float amp=magnitude(fundamental);
    if (amp < 1e-5f) return;
    float rail_fraction=(bottom_n+top_n)/(float)length;
    if (rail_fraction>.70f && bottom_n && top_n) {
        out->kind=2; out->vpp=(float)(top_sum/top_n-bottom_sum/bottom_n);
        out->duty=100.f*high_count/length;
    } else {
        float third = period>7 ? magnitude(fit_tone(x,n,3*ang))/amp : 0;
        if (third>.057f && third<.19f && rail_fraction<.32f) {
            out->kind=3;
            float variance=fmaxf(0,(float)(squares/length-total/length*(total/length)));
            out->vpp=sqrtf(12.f*variance);
        } else {
            out->kind=1; out->vpp=2*amp;
        }
    }
    if (y) {
        Tone t=fit_tone(y,n,ang);
        float other_amp=magnitude(t);
        if (other_amp > .001f) {
            double other_energy=0, err_energy=0;
            /* Qualify the second channel as a tone at the same frequency. */
            for(int i=0;i<n;i++) { double v=y[i]-t.offset; other_energy+=v*v; }
            err_energy = other_energy - .5*(double)n*other_amp*other_amp;
            if (other_energy>0 && err_energy<.25*other_energy) {
                float cross=fundamental.s*t.c-fundamental.c*t.s;
                float dot=fundamental.c*t.c+fundamental.s*t.s;
                out->phase=fabsf(atan2f(cross,dot)*360.f/TAU);
            }
        }
    }
    out->valid=1;
}
