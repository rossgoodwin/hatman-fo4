import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import re,glob,os,sys
FK={}
for f in glob.glob(ROOT+'/deps/formkeys/Mutagen.Bethesda.FormKeys.Fallout4/Fallout4/*.cs'):
    t=os.path.basename(f)[:-3]
    for m in re.finditer(r'> (\w+) => (?:Construct|new)\((?:ModKey\.MakeFormKey\()?(0x[0-9a-fA-F]+)',open(f).read()):FK[(t,m[1])]=int(m[2],16)
if __name__=='__main__':
    t,p=sys.argv[1:3];n=int(sys.argv[3]) if len(sys.argv)>3 else 60
    print('; '.join(f'{a}.{b}={v:X}' if t=='.' else f'{b}={v:X}' for (a,b),v in FK.items() if re.search('^('+t+')$' if t!='.' else '.',a) and re.search(p,b,re.I))[:n*60])
