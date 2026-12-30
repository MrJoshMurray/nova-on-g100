/* fw_addr.h - the only camera addresses that differ between builds 1.31 and 1.30. Also used by entry_g100.S.
 * 1.30 values come from comparing the two firmware files; they have not run on a 1.30 camera yet. */
#ifndef FW_ADDR_H
#define FW_ADDR_H
#if G100_FW == 130
#define FW_VERSION     0x0130
#define FW_DCACHE      0x04F39304
#define FW_TOUCH_FN    0x04E95684
#define FW_TAF_SITE    0x04E95B74
#define FW_TAF_ORIG    0x04E76078
#define FW_LOADER      0x05290140
#define FW_LOADER_WORD 0xF5DCB570
#elif G100_FW == 131
#define FW_VERSION     0x0131
#define FW_DCACHE      0x04F397F4
#define FW_TOUCH_FN    0x04E9516C
#define FW_TAF_SITE    0x04E9565C
#define FW_TAF_ORIG    0x04E75B60
#define FW_LOADER      0x05290678
#define FW_LOADER_WORD 0xF5DBB570
#else
#error "Set G100_FW to 131 or 130"
#endif
#endif
