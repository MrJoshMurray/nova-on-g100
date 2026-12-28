/* i18n_g100.c - English-only strings for the DC-G100 port (the CJK glyph packs do not fit in its RAM). */
#include "i18n.h"
#include "feat.h"
#include "gfx.h"
int i18n_last_error = 0;
int i18n_lang(void) { return 1; }
u32 i18n_generation(void) { return 1; }
const char *tr(const char *en) { return en; }
const glyph *i18n_glyph(const font *f, unsigned cp, const u8 **blob) { (void)f; (void)cp; (void)blob; return 0; }
int i18n_wanted(void) { return 1; }
void i18n_tick(void) {}
void i18n_init(void) {}
int i18n_nlangs(void) { return 1; }
const char *i18n_lang_name(int i) { (void)i; return "English"; }
