#ifndef E2_BOARD_H
#define E2_BOARD_H
#include "stm32h7xx_hal.h"
#include <stdint.h>
#include "sampling.h"
extern const uint32_t *const raw_samples;
extern const char *clock_source;
int board_start(void);
void serial_start(void);
int serial_get(void);
void serial_put(const char *s);
uint32_t read_range(unsigned channel);
unsigned take_keys(void); /* bit 0 HOLD, bit 1 VIEW short, bit 2 VIEW long */
void lcd_start(void);
uint32_t lcd_errors(void);
void lcd_status(const char *message);
void lcd_frame(const FrameInfo *frame, const void *reading, int fft, int held, int calibrated);
#endif
