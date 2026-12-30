/* g100.h - Panasonic DC-G100 (original model), firmware build 1.31. Runtime addresses.
 * C = confirmed on the camera, D = matched by disassembly only. */
#ifndef G100_H
#define G100_H
#include "fw_addr.h"
typedef unsigned char  u8;
typedef unsigned short u16;
typedef unsigned int   u32;
typedef int            i32;
typedef struct { u8 raw[0x20]; } fs_file;
#define FW_T(ret, name, a, ...) static ret (* const name)(__VA_ARGS__) = (ret (*)(__VA_ARGS__))((a) | 1u)
#define FW_A(ret, name, a, ...) static ret (* const name)(__VA_ARGS__) = (ret (*)(__VA_ARGS__))(a)
FW_T(int,       fs_open,  0x04DFB9E0u, fs_file *f, const char *path, int mode, int access); /* D: read 2,0  write 1,1 */
FW_T(int,       fs_close, 0x04DFBB90u, fs_file *f);
FW_T(int,       fs_read,  0x04DFBB9Eu, fs_file *f, void *buf, u32 len);
FW_T(int,       fs_write, 0x04DFBBDCu, fs_file *f, const void *buf, u32 len);
FW_T(long long, fs_seek,  0x04DFBC18u, fs_file *f, int pad, long long off, int whence);
FW_T(int, fw_fs_get_volume, 0x04D6FE1Cu, int vol_id, void **vol);                            /* D */
FW_T(int, fw_fs_find,       0x04D6F9C4u, void *vol, void *spec, int *h, void *buf, int *found, u32 lim, int *h2);
FW_T(int, fw_fs_find_close, 0x04D6FB3Eu, int h, int h2);
FW_A(void, dcache_clean_inv, FW_DCACHE + 0u, void *addr, u32 len);                              /* C */
#define dcache_clean dcache_clean_inv
typedef struct { u32 tskatr, exinf; void (*task)(u32); int itskpri; u32 stksz; void *stk; } ctsk_t;
/* Never use the camera's acre_tsk (0x04BBD2D0): it hands out the lowest free ID, but the camera itself creates tasks
 * 1..234 by fixed ID, some only when needed. Taking one of those stops the camera creating it later (video start
 * locked up). The table holds 237 and nothing uses 235..237. */
FW_T(int, cre_tsk, 0x04BBD5BCu, u32 id, const ctsk_t *c);                                    /* D: 0 = created */
#define TASK_TABLE ((volatile const u32 *)0x06DE6C5Cu) /* D: control block of ID n at [n - 1], 0 = free */
FW_T(int, dly_tsk,  0x04DB14DCu, u32 ms);                                                    /* C */
FW_T(int, key_release, 0x04C7AD52u, u32 pool, volatile u32 *rec);                            /* C */
#define TCB(id) ((const volatile u32 *)(0x06DD4068u + ((id) - 1u) * 0x144u))                 /* C */
/* overlay */
#define OSD_REC  ((volatile u32 *)0x08640F08u)
#define OSD_MGR  ((volatile u32 *)0x0861FA30u)
/* The camera's own layout table gives 960 x 640 for display 0 (rear) and 1280 x 960 for display 1 (viewfinder). */
/* "Someone is using the camera": restarts the Economy timers (display off, sleep). The camera calls this at the end of
 * its key handler and from its touch handler, both of which NOVA cuts short while its menu is open. */
#define ACTIVITY_FN   0x04DFD536u
#define ACTIVITY_WORD 0x4EE3B570u                       /* push {r4-r6, lr}; ldr r6, [pc, #..] */
/* Battery, as read by the camera's own 0x04CFF8A8: level 1-5 = 100, 75, 50, 20, 5 %; level 0, or supply reading above
 * the limit, = external power or not measured yet. */
#define BATT_LEVEL  (*(volatile u16 *)0x04AA9216u)
#define BATT_SUPPLY (*(volatile u16 *)0x04AA9218u)
#define BATT_LIMIT  (*(volatile u16 *)0x04B190ECu)
/* Display mode the camera passes to its display hardware on every overlay swap: 0 = rear 960x640, 1 = viewfinder
 * 1280x960, 12 = viewfinder with half the lines (guides stay off). Set by 0x054D58EA. (0x08475F5C is not it: stays 0.) */
#define OSD_MODE    (*(volatile u32 *)0x084753FCu)
#define DISPLAY_EVF ((u32)(OSD_MODE == 1u || OSD_MODE == 12u))
/* hooks: site, original target */
#define LUT_SITE  0x04E341AAu
#define LUT_ORIG  0x04E3375Cu
#define KEY_SITE  0x04C6784Au
#define KEY_ORIG  0x04D4D0F0u
#define SWAP_SITE 0x054D5C24u
#define SWAP_ORIG 0x054EA4EEu
/* overlay layers (focus box, level, histogram) above the menu's own layer */
#define VIS_SITE  0x04C21968u
#define VIS_ORIG  0x04CB2CBEu
#define VIS_CACHE ((volatile const u8 *)0x06A45850u)   /* D: last mask per output, bit 7 = output on */
FW_T(void, vis_lock,    0x04C21824u, u32 id, u32 *ctx);                                      /* D */
FW_T(void, vis_reapply, 0x04C2185Eu, u32 out, u32 mask, u32 use_cached);                     /* D */
FW_T(void, vis_unlock,  0x04C21DC8u, u32 id, u32 *ctx);                                      /* D */
/* touch: handler entry (r0 = record: u16 x, y, .., [4] = 1 down, 2 up, 3 drag) and tap-to-focus call */
#define TOUCH_FN      (FW_TOUCH_FN + 0u)                      /* D */
#define TOUCH_WORD    0x47F0E92Du                      /* push.w {r4-r10,lr} */
#define TAF_SITE      (FW_TAF_SITE + 0u)                      /* D */
#define TAF_ORIG      (FW_TAF_ORIG + 0u)
/* spare memory: blank in the firmware file and still blank after photos, video and playback on the camera */
#define POOL          0x057E8000u
#define POOL_SIZE     96256u
#define POOL_TAG      0x4C4F5047u
/* RAM loader. Its hook is in the camera's "card size and free space" routine, not a one-off mount routine, so
 * the loader ran again (and reread this file over the running program) each time the camera asked. */
#define LOADER       (FW_LOADER + 0u)
#define LOADER_WORD  (FW_LOADER_WORD + 0u)                       /* push {r4-r6,lr} + first half of bl */
/* state */
#define RTC_HMS   ((volatile const u8 *)0x06A535B0u)   /* D: hour, minute, second */
/* Both JPEG builders pass a private 124-byte effect record to this selector (same layout as on the G100D). */
#define FX_SITE_A 0x04DC3DC0u
#define FX_SITE_B 0x04DC44B0u
#define FX_ORIG   0x04DC3B72u
/* Live View Composite. The merge routine (one 128-byte block: previous, new, result) keeps the brighter value; its
 * only callers are the three worker tasks. State record as on the G100D, at another address. */
#define LND_FN    0x04E122DAu
#define LND_WORD  0x2300B5F0u                           /* push {r4-r7, lr}; movs r3, #0 */
#define LC_STATE  ((volatile u32 *)0x06A46850u)
#define LC_FRAME  LC_STATE[0x28 / 4]                    /* 3 = second light frame */
#define LC_STAGE  LC_STATE[0x30 / 4]                    /* 0 = not in use */
#define REC_STATE (*(volatile u32 *)0x06AF73C0u)       /* D: 0 = idle */
#endif
