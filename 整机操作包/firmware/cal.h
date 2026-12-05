#ifndef E2_CAL_H
#define E2_CAL_H
#include "board.h"
typedef struct {
    float slope_uv, intercept_uv;
    uint32_t measured;
} Calibration;
void cal_load(void);
int cal_save(void);
int cal_set(unsigned ch, unsigned range, unsigned bits, float slope_uv, float intercept_uv);
Calibration cal_get(unsigned ch, unsigned range, unsigned bits);
uint32_t cal_version(void);
int cal_pending(void);
#endif
