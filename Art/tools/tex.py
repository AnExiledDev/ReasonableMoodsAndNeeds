"""Unpacks RimWorld 1.7 textures from Assets.zip to PNG: tex.py <Assets.zip> <out folder> <path regex>"""
import zipfile_zstd,zipfile,struct,sys,os,re
import texture2ddecoder as T
from PIL import Image
EB=[8,8,8,8,8,9,9,8,8,6,7]; IB=[8]*10+[4]; ORD=[9,6,10,5,1,3,4,0,2,7,8]
M=0xFFFFFFFFFFFFFFFF
def rgb(e,p):
    n=e[2];n2=(e[3]+n)&127
    b=[(e[0]+n)&127,(e[1]+n2)&127,n,n2,(e[4]+n)&127,(e[5]+n2)&127]
    r=0
    for i,v in enumerate(b): r|=v<<(p+7*i)
    return r
def unpad(b):
    v=int.from_bytes(b,'little'); return (v&1)|((v>>1)&0x7FFFFFFE)
def join7(s,n):
    c=s[:n]; cnt=[c.count(k) for k in range(11)]; ea=[0]*11; ia=[0]*11; p=n
    for k in ORD: ea[k]=p; p+=cnt[k]*EB[k]
    for k in ORD: ia[k]=p; p+=cnt[k]*IB[k]
    assert p==len(s),(p,len(s))
    out=bytearray()
    for k in c:
        e=s[ea[k]:ea[k]+EB[k]]; x=s[ia[k]:ia[k]+IB[k]]; ea[k]+=EB[k]; ia[k]+=IB[k]
        if k==6: lo=0x40|rgb(e,7)|e[6]<<49|e[7]<<56|e[8]<<63; hi=x
        elif k==9: lo=0x40|rgb(e,7)|0xFFFE000000000000; hi=x
        elif k==5: lo=0x20|e[0]<<6|rgb(e[1:],8)|e[7]<<50|e[8]<<58; hi=(e[8]>>6|unpad(x[:4])<<2|unpad(x[4:])<<33)
        elif k==10: lo=0x20|rgb(e,8)|0x3FC000000000000|e[6]<<58; hi=(e[6]>>6|unpad(x)<<2)
        else: out+=e+x; continue
        out+=(lo&M).to_bytes(8,'little')+(hi if isinstance(hi,bytes) else (hi&M).to_bytes(8,'little'))
    return bytes(out)
def fields(s,fs):
    t=sum(fs); n=len(s)//t; out=bytearray(len(s)); o=0
    for f in fs:
        for b in range(f): out[o+b::t]=s[n*o+b:n*o+n*f:f]
        o+=f
    return bytes(out)
def decode(b,split):
    h,w=struct.unpack_from('<II',b,12); mips=max(1,struct.unpack_from('<I',b,28)[0]); sw=struct.unpack_from('<I',b,32)[0]; f=struct.unpack_from('<I',b,128)[0]
    s=b[148:]; bs={98:16,99:16,71:8,72:8,80:8,83:16,77:16,78:16}.get(f)
    if bs and split:
        n=sum(((max(1,w>>i)+3)//4)*((max(1,h>>i)+3)//4) for i in range(mips))
        s=join7(s,n) if f in(98,99) else fields(s,{71:[4,4],72:[4,4],80:[2,6],83:[2,6,2,6]}[f])
    if bs:
        fn={98:T.decode_bc7,99:T.decode_bc7,71:T.decode_bc1,72:T.decode_bc1,80:T.decode_bc4,83:T.decode_bc5,77:T.decode_bc3,78:T.decode_bc3}[f]
        im=Image.frombytes('RGBA',(w,h),fn(s,w,h),'raw','BGRA')
    elif f in(28,29): im=Image.frombytes('RGBA',(w,h),s[:w*h*4])
    elif f==61: im=Image.frombytes('L',(w,h),s[:w*h]).convert('RGBA')
    else: raise ValueError(f'fmt {f}')
    if sw: print('  swizzle',hex(sw))
    return im
if __name__=='__main__':
    z=zipfile.ZipFile(sys.argv[1]); out=sys.argv[2]; pat=re.compile(sys.argv[3])
    for i in z.infolist():
        n=i.filename
        if not pat.search(n) or '.dds' not in n: continue
        n=n.replace('Resources/Textures/','')
        assert '..' not in n and not n.startswith('/')
        o=os.path.join(out,re.sub(r'\.(psd|png|jpg|tga)?\.?dds(\.split)?$','',n)+'.png')
        if os.path.exists(o): continue
        try: im=decode(z.read(i),n.endswith('.split'))
        except Exception as e: print('FAIL',n,e); continue
        os.makedirs(os.path.dirname(o),exist_ok=True); im.save(o); print(n,im.size)
