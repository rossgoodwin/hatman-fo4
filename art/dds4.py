"""PNG -> DDS the way Fallout 4 wants it: BC1/BC3 colour, BC5 normals, BC5 spec+gloss."""
import os as _os;ROOT=_os.environ.get('HATMAN_ROOT') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import etcpak,struct,numpy as np,os;from PIL import Image
T=ROOT+'/art/tex/';O=ROOT+'/mod/Textures/HatMan/';os.makedirs(O,exist_ok=True)
def enc(b,w,h,k):
    if k=='BC5':d=np.frombuffer(b.tobytes(),np.uint8).reshape(h,w,4);return bytes(etcpak.compress_bc5(d[...,[0,1,2,3]].tobytes(),w,h))
    d=b[...,[2,1,0,3]] if SWAP else b
    return bytes((etcpak.compress_bc1_dither if k=='BC1' else etcpak.compress_bc3)(d.tobytes(),w,h))
SWAP=False
def dds(im,out,k,cover=False,nrm=False):
    im=im.convert('RGBA');w,h=im.size;m=[];cur=np.asarray(im).astype(np.float32)/255;ref=(cur[...,3]>.43).mean() if cover else None
    while True:
        a=cur.copy()
        if ref is not None and ref<.999:
            lo,hi=.2,4
            for _ in range(14):
                s=(lo+hi)/2
                if(a[...,3]*s>.43).mean()<ref:lo=s
                else:hi=s
            a[...,3]=np.clip(a[...,3]*s,0,1)
        H,W=a.shape[:2];b=(np.clip(a,0,1)*255+.5).astype(np.uint8);ph,pw=max(4,-(-H//4)*4),max(4,-(-W//4)*4)
        if(ph,pw)!=(H,W):b=np.pad(b,((0,ph-H),(0,pw-W),(0,0)),'edge')
        m.append(enc(np.ascontiguousarray(b),pw,ph,k))
        if W==1 and H==1:break
        nh,nw=max(1,H//2),max(1,W//2);cur=cur[:nh*2 if H>1 else 1,:nw*2 if W>1 else 1].reshape(nh,-1,nw,2 if W>1 else 1,4).mean((1,3))
        if nrm:v=cur[...,:3]*2-1;v/=np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-5);cur[...,:3]=v*.5+.5
    cc={'BC1':b'DXT1','BC3':b'DXT5','BC5':b'ATI2'}[k];hd=struct.pack('<4sIIIIIII44x',b'DDS ',124,0xA1007,h,w,len(m[0]),1,len(m))+struct.pack('<II4sIIIII',32,4,cc,0,0,0,0,0)+struct.pack('<IIIII',0x401008,0,0,0,0);assert len(hd)==128;open(O+out,'wb').write(hd+b''.join(m))
def L(f):return Image.open(T+f)
def dark(im,k):
    a=np.asarray(im.convert('RGBA')).astype(np.float32);a[...,:3]=255*((a[...,:3]/255)**2.2*k)**(1/2.2);return Image.fromarray(a.astype('u1'))
def main():
    for n,g in(('skin',.42),('cloth',.16),('hat',.22)):
        d=np.asarray(L(n+'_d.png').convert('RGBA')).copy();q=np.asarray(L(n+'_n.png').convert('RGBA')).copy()
        if n=='skin':k=d[...,:3].sum(-1)==0;d[k,:3]=(16,15,15);k=q[...,:3].sum(-1)<12;q[k]=(128,128,255,30)
        dds(Image.fromarray(d),n+'_d.dds','BC3' if n=='cloth' else 'BC1',n=='cloth');dds(Image.fromarray(q),n+'_n.dds','BC5',nrm=True);s=np.zeros_like(q);s[...,0]=np.minimum(q[...,3]*1.1,255);s[...,1]=255*g*(.6+.4*q[...,3]/255.);s[...,3]=255;dds(Image.fromarray(s).resize((1024,1024)),n+'_s.dds','BC5')
    for n in 'plaster tile lino ceil steel wood linen syrup rubber redpaint bluepaint yellowpaint bottle wax atlas'.split():
        al=n=='atlas';dds(dark(L(n+'_d.png'),1. if n in('syrup','bottle','atlas','rubber') else .74),n+'_d.dds','BC3' if al else 'BC1',al);dds(L(n+'_n.png'),n+'_n.dds','BC5',nrm=True);dds(L(n+'_s.png').resize((1024,1024) if al else (512,512)),n+'_s.dds','BC5')
    dds(L('smoke.png'),'smoke.dds','BC3');dds(L('glow.png'),'glow.dds','BC3')
    y,x=np.mgrid[0:128,0:64];u=(x/63-.5)*2;v=1-y/127;w=np.interp(v,[0,.12,.3,.6,1],[.12,.55,.62,.3,.0]);a=np.clip(1-np.abs(u)/np.maximum(w,.02),0,1)**.8*np.clip(v*12,0,1);c=np.stack([a*0+1,.55+.45*np.clip(1-v*1.1+a*.5,0,1),.2+.8*np.clip(a-.5-v*.5,0,1)],-1);dds(Image.fromarray((np.dstack([c,a])*255).astype('u1')),'flame.dds','BC3')
if __name__=='__main__':
    # find the encoder's channel order by decoding with an unrelated reader
    t=np.zeros((64,64,4),np.uint8);t[...,0]=220;t[...,1]=60;t[...,2]=20;t[...,3]=255
    dds(Image.fromarray(t),'_t.dds','BC1');r=np.asarray(Image.open(O+'_t.dds').convert('RGB'))[32,32];SWAP=bool(r[0]<100);dds(Image.fromarray(t),'_t.dds','BC1');r=np.asarray(Image.open(O+'_t.dds').convert('RGB'))[32,32];assert abs(int(r[0])-220)<12,r
    dds(Image.fromarray(t),'_t.dds','BC5');r=np.asarray(Image.open(O+'_t.dds').convert('RGB'))[32,32];print('bc5 decode',r);assert abs(int(r[0])-220)<12 and abs(int(r[1])-60)<12
    os.remove(O+'_t.dds');main();os.system(f'ls {O} | wc -l; du -sh {O}')
