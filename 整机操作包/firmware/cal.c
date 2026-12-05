#include "cal.h"
#include <math.h>
#include <string.h>
#define CAL_MAGIC 0x45324332u
typedef struct {
    uint32_t magic, format, sequence, uid[3];
    Calibration table[2][2][2];
    uint32_t crc;
    uint8_t padding[4];
} Record;
_Static_assert(sizeof(Record) % 32 == 0, "H753 flashword must be 32 bytes");
static Record current __attribute__((aligned(32)));
static int slot = -1, pending;
static const uint32_t address[2] = {0x081c0000u, 0x081e0000u};

static uint32_t checksum(const Record *r) {
    const uint8_t *p = (const uint8_t *)r;
    uint32_t crc = 0xffffffffu;
    for (unsigned i = 0; i < offsetof(Record, crc); i++) {
        crc ^= p[i];
        for (unsigned k = 0; k < 8; k++)
            crc = (crc >> 1) ^ ((0u - (crc & 1)) & 0xedb88320u);
    }
    return ~crc;
}
static int valid(const Record *r) {
    return r->magic == CAL_MAGIC && r->format == 1 && r->uid[0] == HAL_GetUIDw0() &&
           r->uid[1] == HAL_GetUIDw1() && r->uid[2] == HAL_GetUIDw2() && r->crc == checksum(r);
}
void cal_load(void) {
    for (int i = 0; i < 2; i++) {
        const Record *r = (const Record *)address[i];
        if (valid(r) && (slot < 0 || (int32_t)(r->sequence - current.sequence) > 0)) {
            current = *r;
            slot = i;
        }
    }
    if (slot >= 0)
        return;
    current.magic = CAL_MAGIC;
    current.format = 1;
    current.uid[0] = HAL_GetUIDw0();
    current.uid[1] = HAL_GetUIDw1();
    current.uid[2] = HAL_GetUIDw2();
    for (int ch = 0; ch < 2; ch++)
        for (int range = 0; range < 2; range++)
            for (int index = 0; index < 2; index++) {
                const float gain = range ? 10.09f : 1.0f;
                const float first = 1.32f * (1 + 30.1f / 120.0f);
                const float center = 1.65f + (first - 1.65f) * gain;
                float inverse = -120.0f / (30.1f * gain);
                current.table[ch][range][index] = (Calibration){
                    3300000.0f * inverse / (index ? 4095 : 1023), -1000000.0f * center * inverse, 0};
            }
}
Calibration cal_get(unsigned ch, unsigned range, unsigned bits) {
    return current.table[ch][range][bits == 12];
}
int cal_set(unsigned ch, unsigned range, unsigned bits, float slope, float origin) {
    if (ch > 1 || range > 1 || (bits != 10 && bits != 12) || !isfinite(slope) || !isfinite(origin) ||
        !(slope < -1 && slope > -100000) || fabsf(origin) > 25000000.0f)
        return 0;
    current.table[ch][range][bits == 12] = (Calibration){slope, origin, 1};
    pending = 1;
    return 1;
}
int cal_save(void) {
    if (!pending)
        return 1;
    int target = slot == 0 ? 1 : 0;
    uint32_t previous = current.sequence;
    current.sequence++;
    current.crc = checksum(&current);
    uint32_t err;
    FLASH_EraseInitTypeDef erase = {.TypeErase = FLASH_TYPEERASE_SECTORS,
                                    .Banks = FLASH_BANK_2,
                                    .Sector = target ? FLASH_SECTOR_7 : FLASH_SECTOR_6,
                                    .NbSectors = 1,
                                    .VoltageRange = FLASH_VOLTAGE_RANGE_3};
    int ok = HAL_FLASH_Unlock() == HAL_OK;
    if (ok) {
        __HAL_FLASH_CLEAR_FLAG(FLASH_FLAG_ALL_ERRORS_BANK2);
        ok = HAL_FLASHEx_Erase(&erase, &err) == HAL_OK;
    }
    for (unsigned off = 0; ok && off < sizeof(current); off += 32)
        ok = HAL_FLASH_Program(FLASH_TYPEPROGRAM_FLASHWORD, address[target] + off,
                               (uintptr_t)&current + off) == HAL_OK;
    HAL_FLASH_Lock();
    __DSB();
    if (ok && valid((const Record *)address[target])) {
        slot = target;
        pending = 0;
        return 1;
    }
    current.sequence = previous;
    return 0;
}
uint32_t cal_version(void) {
    return current.sequence;
}
int cal_pending(void) {
    return pending;
}
