"""mkd64.py out.d64 "DISK NAME" id boot.prg "FILE NAME" stream.bin disk.inc : the starter as a normal file on track 17 downwards, the stream on the
tracks 1-16 and 19-35 in the order of drive.s (the steps from sector to sector must be the same: disk.inc)"""
import sys
sects=lambda t:21 if t<18 else 19 if t<25 else 18 if t<31 else 17
off=lambda t,s:(sum(sects(i) for i in range(1,t))+s)*256
def build(name,did,boot,fname,stream,il):
    D=bytearray(off(36,0)); used=set(); pet=lambda s,n:s.upper().encode('ascii').ljust(n,b'\xa0')[:n]
    free=[(17,(k*10)%21+(1 if k>=21 else 0)) for k in range(21)]; free=[(17,s) for s in sorted(range(21),key=lambda s:(s*2)%21)]
    n=(len(boot)+253)//254; assert n<=21,'the starter is longer than one track'; ch=free[:n]
    for i,(t,s) in enumerate(ch):
        b=boot[i*254:i*254+254]; o=off(t,s); D[o:o+2]=bytes(ch[i+1]) if i+1<n else bytes([0,len(b)+1]); D[o+2:o+2+len(b)]=b; used.add((t,s))
    order=[]
    for t in [*range(1,17),*range(19,36)]:
        s=0
        for _ in range(sects(t)): order.append((t,s)); assert (t,s) not in order[:-1]; s=(s+il[sects(t)])%sects(t)
    m=(len(stream)+255)//256; assert m<=len(order),'the stream does not fit'
    for i in range(m): t,s=order[i]; D[off(t,s):off(t,s)+256]=stream[i*256:i*256+256].ljust(256,b'\0'); used.add((t,s))
    used|={(18,0),(18,1)}; o=off(18,1); D[o:o+2]=bytes([0,255]); D[o+2:o+5]=bytes([0x82,*ch[0]]); D[o+5:o+21]=pet(fname,16); D[o+30]=n
    b=off(18,0); D[b:b+4]=bytes([18,1,0x41,0]); D[b+0x90:b+0xAB]=pet(name,16)+b'\xa0\xa0'+pet(did,2)+b'\xa02A'+b'\xa0'*4
    for t in range(1,36):
        bits=sum(1<<s for s in range(sects(t)) if (t,s) not in used); D[b+4*t:b+4*t+4]=bytes([bin(bits).count('1'),bits&255,bits>>8&255,bits>>16&255])
    return bytes(D),m
if __name__=='__main__':
    a=sys.argv; il={int(l[2:4]):int(l.split('=')[1]) for l in open(a[7]) if l[:2]=='IL'}; d,m=build(a[2],a[3],open(a[4],'rb').read(),a[5],open(a[6],'rb').read(),il); open(a[1],'wb').write(d); print(f'{a[1]}: {m} of 643 stream sectors used')
