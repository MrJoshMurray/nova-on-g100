ENTRY(_start)
MEMORY { LDR (rwx) : ORIGIN = 0x05385000, LENGTH = 0x6B000 }
SECTIONS {
  .text : { KEEP(*(.text.head)) *(.text*) *(.rodata*) . = ALIGN(4); } > LDR
  .data : { *(.data*) . = ALIGN(64); } > LDR
  __img_end = .;
  .bss (NOLOAD) : { . = ALIGN(64); __bss_start = .; KEEP(*(.bss.state)) *(.bss*) *(COMMON) *(.far*) . = ALIGN(64); __bss_end = .; } > LDR
  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) *(.ARM.attributes) }
}
