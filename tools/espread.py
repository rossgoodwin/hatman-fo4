import struct,zlib,sys
from collections import defaultdict
class Rec:
    __slots__=('t','fl','id','ver','data','path')
    def subs(s):
        d=s.data
        if s.fl&0x40000:d=zlib.decompress(d[4:])
        o=[];p=0;big=None
        while p<len(d):
            t=d[p:p+4].decode('latin1');n=struct.unpack_from('<H',d,p+4)[0];p+=6
            if t=='XXXX':big=struct.unpack_from('<I',d,p)[0];p+=n;continue
            if big is not None:n=big;big=None
            o.append((t,d[p:p+n]));p+=n
        return o
    def edid(s):
        for t,d in s.subs():
            if t=='EDID':return d[:-1].decode('latin1')
def read(path):
    b=open(path,'rb').read();R=[]
    def walk(p,e,gp):
        while p<e:
            t=b[p:p+4]
            if t==b'GRUP':
                n,l,k=struct.unpack_from('<III',b,p+4);walk(p+24,p+n,gp+((k,l),));p+=n
            else:
                n,fl,i=struct.unpack_from('<III',b,p+4);r=Rec();r.t=t.decode();r.fl=fl;r.id=i;r.ver=struct.unpack_from('<H',b,p+20)[0];r.data=b[p+24:p+24+n];r.path=gp;R.append(r);p+=24+n
        assert p==e,(p,e)
    walk(0,len(b),());return R
def show(r,lim=60):
    print(f'== {r.t} {r.id:08X} fl={r.fl:X} v{r.ver} path={[(k,hex(l)) for k,l in r.path]}')
    for t,d in r.subs():
        a=''.join(chr(c) if 32<=c<127 else '.' for c in d[:lim]);print(f'  {t} {len(d)} {d[:lim].hex(" ",4)}  |{a}|')
