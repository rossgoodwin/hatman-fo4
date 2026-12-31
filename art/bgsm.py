"""Read and write Fallout 4 BGSM v2 materials. Self-check: every vanilla-format sample must rewrite byte for byte."""
import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import struct,glob
Fm=[('tile','I'),('uo','f'),('vo','f'),('us','f'),('vs','f'),('alpha','f'),('blend','B'),('bs','I'),('bd','I'),('aref','B'),('atest','B'),('zw','B'),('zt','B'),('ssr','B'),('wssr','B'),('decal','B'),('two','B'),('dnf','B'),('nonocc','B'),('refr','B'),('refrf','B'),('refrp','f'),('env','B'),('envs','f'),('g2p','B')]
Tx=['d','n','s','grey','envm','glow','inner','wrink','disp']
S2=[('edaref','B'),('rim','B'),('rimp','f'),('backp','f'),('sss','B'),('sssr','f'),('spec','B'),('sr','f'),('sg','f'),('sb','f'),('smult','f'),('smooth','f'),('fres','f'),('w1','f'),('w2','f'),('w3','f'),('w4','f'),('w5','f'),('w6','f')]
S3=[('aniso','B'),('emit','B')];S4=[('emult','f'),('msn','B'),('exte','B'),('backl','B'),('recv','B'),('hide','B'),('cast','B'),('diss','B'),('asm','B'),('glowm','B'),('envw','B'),('enve','B'),('hair','B'),('hr','f'),('hg','f'),('hb','f'),('tree','B'),('face','B'),('skin','B'),('tess','B'),('t1','f'),('t2','f'),('t3','f'),('t4','f'),('t5','f'),('gps','f'),('skew','B')]
DEF=dict(tile=3,uo=0,vo=0,us=1,vs=1,alpha=1,blend=0,bs=6,bd=7,aref=128,atest=0,zw=1,zt=1,ssr=0,wssr=0,decal=0,two=0,dnf=0,nonocc=0,refr=0,refrf=0,refrp=0,env=0,envs=1,g2p=0,edaref=0,rim=0,rimp=2,backp=0,sss=0,sssr=.3,spec=1,sr=1,sg=1,sb=1,smult=1,smooth=1,fres=5,w1=-1,w2=-1,w3=-1,w4=-1,w5=-1,w6=-1,root='',aniso=0,emit=0,er=1,eg=1,eb=1,emult=1,msn=0,exte=0,backl=0,recv=1,hide=0,cast=1,diss=0,asm=0,glowm=0,envw=0,enve=0,hair=0,hr=.5,hg=.5,hb=.5,tree=0,face=0,skin=0,tess=0,t1=-.5,t2=10,t3=1,t4=1,t5=0,gps=1,skew=0)
def st(s):b=s.encode()+b'\0';return struct.pack('<I',len(b))+b
def write(**k):
    v={**DEF,**{t:'' for t in Tx},**k};P=lambda L:b''.join(struct.pack('<'+f,v[n]) for n,f in L)
    return b'BGSM'+struct.pack('<I',2)+P(Fm)+b''.join(st(v[t]) for t in Tx)+P(S2)+st(v['root'])+P(S3)+(struct.pack('<3f',v['er'],v['eg'],v['eb']) if v['emit'] else b'')+P(S4)
def read(b):
    assert b[:4]==b'BGSM' and struct.unpack_from('<I',b,4)[0]==2;p=8;v={}
    def P(L):
        nonlocal p
        for n,f in L:v[n]=struct.unpack_from('<'+f,b,p)[0];p+=struct.calcsize('<'+f)
    def s():
        nonlocal p;n=struct.unpack_from('<I',b,p)[0];p+=4;r=b[p:p+n];p+=n;return r[:-1].decode('latin1') if n else None
    P(Fm)
    for t in Tx:v[t]=s()
    P(S2);v['root']=s();P(S3)
    if v['emit']:P([('er','f'),('eg','f'),('eb','f')])
    P(S4);assert p==len(b),(p,len(b));return v
if __name__=='__main__':
    n=0
    for f in glob.glob(ROOT+'/deps/pynifly/tests/tests/FO4/Materials/**/*.[bB][gG][sS][mM]',recursive=True):
        b=open(f,'rb').read()
        try:v=read(b);w=write(**{k:x for k,x in v.items() if x is not None});print('same' if w==b else 'DIFF %d %d'%(len(w),len(b)),f.split('Materials/')[1]);n+=1
        except AssertionError as e:print('skip',struct.unpack_from('<I',b,4)[0],f.split('Materials/')[1],e)
