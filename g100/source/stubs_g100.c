/* Camera features NOVA has on other models that this port does not provide yet: refuse, never pretend. */
#include "plat.h"
int g100d_apply_video_bitrates(int a, int b) { (void)a; (void)b; return 1; }
int g100d_set_rec_limit_off(int off) { return off ? 0 : 4; }
int g100d_set_sscan(int on, u32 hz) { (void)hz; return !on; }
int g100d_tune_sscan(u32 hz) { (void)hz; return 0; }
int g100d_set_opengate(int m) { return !m; }
int g100d_set_alli(int on) { return !on; }
int g100d_is_4kphoto(void) { return 0; }
int g100d_rec_fmt_is_mp4(void) { return 0; }
int g100d_efc_sync(void) { return 1; }
int g100d_livend_sync(void) { return 1; }
