"""Build plat_g100.c: new camera layer + the shared, camera-neutral parts of plat_g100d.c."""
src=open('../../developer/src/plat_g100d.c',encoding='utf8').read()
def cut(a,b):
    i=src.index(a);j=src.index(b,i);return src[i:j]
memhelpers=cut('/* ---- Standard C memory helpers','/* ---- Persistent diagnostic')
fileio=cut('/* File I/O (SD card','/* Directory listing wrappers')
listing=cut('/* Directory listing wrappers','/* Physically isolated')
stubs=cut('/* Physically isolated','/* Verified G100D rec_movie.c')
stubs2=cut('static const u8 rom_fam0','/* ---- Map G100D raw key bits')
fileio=fileio.replace('g_state.last_file_rc','S.last_file_rc')
out=open('plat_head.c').read()
for k,v in dict(MEMHELPERS=memhelpers,FILEIO=fileio,LISTING=listing,STUBS=stubs,STUBS2=stubs2).items():
    assert out.count('/*@%s@*/'%k)==1;out=out.replace('/*@%s@*/'%k,v)
open('out/plat_g100.c','w',encoding='utf8').write(out)
