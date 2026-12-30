#include "fw_addr.h"
    .syntax unified
    .thumb
    .section .text.head, "ax", %progbits
    .align 2
    .global _start
_start:
    .ascii "G100"
    .thumb_func
    b.w g100_main
/* The three entries below must never move: hooks stay patched over a power-switch restart. */
    .thumb_func
    .global lut_tramp
lut_tramp:                      /* +0x08 */
    push {r4, lr}
    mov r4, r0
    bl lut_pre
    mov r0, r4
    ldr.w r12, lut_orig
    blx r12
    pop {r4, pc}
    .balign 0x20
    .thumb_func
    .global key_tramp
key_tramp:                      /* +0x20 */
    push {r4, lr}
    mov r4, r0
    bl key_filter
    cbnz r0, 1f
    mov r0, r4
    ldr.w r12, key_orig
    blx r12
1:  pop {r4, pc}
    .balign 0x20
    .thumb_func
    .global swap_tramp
swap_tramp:                     /* +0x40 */
    push {r4, r5, r6, lr}
    mov r4, r0
    mov r5, r1
    mov r0, r1
    bl swap_hold
    cbnz r0, 1f
    mov r0, r4
    mov r1, r5
    ldr.w r12, swap_orig
    blx r12
1:  pop {r4, r5, r6, pc}
    .balign 0x20
    .thumb_func
    .global vis_tramp
vis_tramp:                      /* +0x60 */
    push {r4, lr}
    mov r4, r0
    bl vis_pre
    mov r0, r4
    ldr.w r12, vis_orig
    blx r12
    pop {r4, pc}
    .balign 0x20
    .thumb_func
    .global info_tramp
info_tramp:                     /* +0x80: replaces the first instruction pair of the RAM loader */
    push {r0, r1, r2, lr}
    bl nova_alive
    cmp r0, #0
    pop {r0, r1, r2, lr}
    bne 1f
    push {r4, r5, r6, lr}       /* not running (after a restart): what the loader did, then on with it */
    ldr r2, info_orig
    blx r2
    ldr r2, loader_rest
    bx r2
1:  ldr r2, info_orig           /* running: only the camera's own call, no card access */
    bx r2
    .align 2
info_orig:   .word 0x04C6C25D
loader_rest: .word FW_LOADER + 7
    .balign 0x20
    .thumb_func
    .global touch_tramp
touch_tramp:                    /* replaces the first instruction of the camera's touch handler (both callers) */
    push {r0, r1, r2, r3, r4, lr}
    bl touch_pre
    cmp r0, #0
    pop {r0, r1, r2, r3, r4, lr}
    bne 1f
    push.w {r4, r5, r6, r7, r8, r9, r10, lr}
    ldr.w r12, touch_rest
    bx r12
1:  bx lr
    .align 2
touch_rest:  .word FW_TOUCH_FN + 5
    .balign 0x20
    .thumb_func
    .global taf_tramp
taf_tramp:                      /* live-view tap to focus: not while the menu is open */
    push {r0, r1, r2, lr}
    bl menu_owns_input
    cmp r0, #0
    pop {r0, r1, r2, lr}
    bne 1f
    ldr.w r12, taf_orig
    bx r12
1:  bx lr
    .align 2
taf_orig:    .word FW_TAF_ORIG + 1
    .balign 0x20
    .thumb_func
    .global fx_tramp
fx_tramp:                       /* JPEG effect selector: r0 = effect record, r1 = result */
    push {r0, r1, r2, lr}
    bl fx_pre
    pop {r0, r1, r2, lr}
    ldr.w r12, fx_orig
    bx r12
    .align 2
fx_orig:     .word 0x04DC3B73
    .balign 0x20
    .thumb_func
    .global lnd_tramp
lnd_tramp:                      /* replaces the first two instructions of the composite merge routine */
    push {r0, r1, r2, lr}
    bl lnd_merge
    cmp r0, #0
    pop {r0, r1, r2, lr}
    bne 1f
    push {r4, r5, r6, r7, lr}
    movs r3, #0
    ldr.w r12, lnd_rest
    bx r12
1:  bx lr
    .align 2
lnd_rest:    .word 0x04E122DF
vis_orig:  .word 0x04CB2CBF
lut_orig:  .word 0x04E3375D
key_orig:  .word 0x04D4D0F1
swap_orig: .word 0x054EA4EF
