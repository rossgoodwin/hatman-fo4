import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys;sys.path.insert(0,ROOT+'/tools');from espread import *
V=ROOT+'/deps/samples/0utKast_fallout4-vault13-chronicles/edition_en/build_out/Vault13Chronicles.esp';M=ROOT+'/deps/samples/YetAnotherModder_Fallout-4-Mantella-Mod/Mantella.esp'
def s2(r,lim=44,mx=40):
    print(f'== {r.t} {r.id:08X} fl={r.fl:X} v{r.ver} {[(k,hex(l)) for k,l in r.path]}')
    for i,(t,d) in enumerate(r.subs()):
        if i>mx:print('  ...');break
        a=''.join(chr(c) if 32<=c<127 else '.' for c in d[:lim]);print(f'  {t} {len(d)} {d[:lim].hex(" ",4)} |{a}|')
