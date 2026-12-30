"""pages_g100.c: NOVA-on-G100D's pages without the rows this model cannot use yet."""
import os
s=open('../../developer/simulator/pages_g100d.c',encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
def drop(start):                              # drop one item row
    global s
    assert s.count(start)==1,start
    i=s.index(start);j=s.index('\n',i);s=s[:i]+s[j+1:]
for r in (' {"Highlight diffusion"',' {"Film halation"',' {"Open NOVA with"',
          ' {"3rd-party lens EFC"','    ABOUT_ROW("Shutter count"','    ABOUT_ROW("Power count"'):drop(r)
rep('return "DC-G100D"','return "DC-G100"');rep('return "V1.5"','return "%s"'%os.environ.get('G100_VER','1.31'))
rep('    ABOUT_ROW("Port by", IC_CHECK_CIRCLE, inf_port),','    ABOUT_ROW("G100D port by", IC_CHECK_CIRCLE, inf_port),')
rep('#undef ABOUT_ROW','#undef ABOUT_ROW\n')
rep('    ABOUT_ROW("Firmware", IC_MEMORY, inf_fw),','    ABOUT_ROW("Firmware", IC_MEMORY, inf_fw),\n    ABOUT_ROW("Spare memory check", IC_MEMORY, inf_spare),\n    ABOUT_ROW("Last touch", IC_MEMORY, inf_info),\n    ABOUT_ROW("Display in use", IC_MEMORY, inf_disp),\n    ABOUT_ROW("JPEGs with grain", IC_MEMORY, inf_grain),\n    ABOUT_ROW("LiveND frames", IC_MEMORY, inf_lnd),\n    ABOUT_ROW("NOVA at last switch-off", IC_MEMORY, inf_was),')
rep('static const char *inf_ver(item *it)','extern const char *g100_before_text(void);\nstatic const char *inf_was(item *it) { (void)it; return g100_before_text(); }\nextern const char *g100_livend_text(void);\nstatic const char *inf_lnd(item *it) { (void)it; return g100_livend_text(); }\nextern const char *g100_grain_text(void);\nstatic const char *inf_grain(item *it) { (void)it; return g100_grain_text(); }\nextern const char *g100_display_text(void);\nstatic const char *inf_disp(item *it) { (void)it; return g100_display_text(); }\nextern const char *g100_touch_text(void);\nstatic const char *inf_info(item *it) { (void)it; return g100_touch_text(); }\nextern const char *g100_spare_text(void);\nstatic const char *inf_spare(item *it) { (void)it; return g100_spare_text(); }\nstatic const char *inf_ver(item *it)')
rep('{&pg_looks, &pg_video, &pg_over, &pg_disp, &pg_tools, &pg_about}','{&pg_looks, &pg_over, &pg_disp, &pg_tools, &pg_about}')
rep('"Shows the active look while shooting"','"Shows the active look for a few seconds after NOVA closes"')
rep('    ABOUT_ROW("G100D port by"','    ABOUT_ROW("G100 port by", IC_CHECK_CIRCLE, inf_port100),\n    ABOUT_ROW("G100D port by"')
rep('static const char *inf_ver(item *it)','static const char *inf_port100(item *it) { (void)it; return "MrJoshua"; }\nstatic const char *inf_ver(item *it)')
rep(' {"Outside the frame"',' {"Picture shape", IT_CHOICE, FL_NEW, IC_CROP_FREE, &g100_shape, SHAPES, N(SHAPES), 0,0,0,0, 0, 0, "Match this to the photo or video format you are shooting", 0},\n {"Outside the frame"')
rep('static item it_over[] = {','extern int g100_shape;\nstatic const char *const SHAPES[] = {"3:2", "16:9", "4:3", "1:1"};\nstatic item it_over[] = {')
rep('12-bit RAW averaging inside Live View Composite (M mode, tripod; auto-stops at target ND or press shutter)','Averages frames in Live View Composite (M mode, tripod). Press the shutter to finish')
rep('JPEG only. After startup, load a film or adjust grain to activate.','JPEG only. Not shown in live view. Film default uses the level set for each film.')
open('out/pages_g100.c','w',encoding='utf8').write(s)
