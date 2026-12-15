"""Regression check for LOOM's per-line crossing mask and tunnel palette."""
import os,struct,subprocess,math
from pathlib import Path
root=Path(__file__).resolve().parent.parent
cap=Path(os.environ.get("LATENTCAP",root.parents[1]/"amiga_work/tools/vAmiga/build/LatentCap.exe"))
rom=os.environ.get("AMIGA_ROM","D:/Emulators/WinUAE/ROMs/KICK13.ROM")
out=root/"check"/"warp"
out.parent.mkdir(exist_ok=True)
def dump(f,kind):
    return Path(f"{out}_d{f:05}_{kind}").read_bytes()
def copper(f):
    b=dump(f,"chip.bin")
    start=int(dump(f,"regs.txt").split(b"COP1LC ")[1][:6],16)
    return b[start:start+6464]
def frame(f):
    for k in ("slow.bin","chip.bin"):
        b=dump(f,k)
        i=b.find(b"LOOM5F")
        if i>=0:return struct.unpack_from(">4H",b,i+6)
    raise RuntimeError("Missing frame meter")
def capture(times):
    subprocess.run([cap,"--rom",rom,"--adf",root/"loom.adf","--out",out,
        "--set","AGNUS.REVISION=OCS","--frames",str(max(times)+1),
        "--dump",",".join(map(str,times))],check=True)
capture([1600])
origin=1600-frame(1600)[2]
assert 0<origin<1600
woven=[origin+320*p+q for p in (1,2,6) for q in (48,140,251)]
tunnel=[origin+2240+i for i in range(236,273)]
capture(woven+tunnel+[origin+3220])
def priority(part,row):
    # Independent reference, in pixel coordinates. Rasterize the rear
    # pair first and erase anything covered by a front-facing rail.
    bits=bytearray(512)
    if part==1:
        angle=row*math.pi/32
        dx=round(10*math.sin(angle)+3*math.sin(2*angle),6)
        for x in range(512):
            bits[x]=abs((x-dx+12)%64-47)<2
    else:
        for k in (1,2,0,3):
            u=row*math.pi/128+k*math.pi/2
            z=math.cos(u)
            center=256+108*math.sin(u)
            width=1+abs(z)*(21+6*z)
            for x in range(512):
                if abs(x-center)<width:bits[x]=z<0
    return int(''.join(map(str,bits)),2).to_bytes(64,'big')
expected={p:[priority(p,r) for r in range(64)] for p in (1,2)}
for f in woven:
    part=(f-origin)//320
    chip=dump(f,'chip.bin')
    c=copper(f)
    base=struct.unpack_from(">H",c,54)[0]
    high=struct.unpack_from('>H',c,50)[0]<<16
    if part==6:
        # Translucent foil must ignore plane five.
        for n in range(58,122,4):assert c[n:n+2]==c[n+64:n+66]
    else:
        for row,bits in enumerate(expected[part]):
            addr=high+base+128*row
            assert chip[addr:addr+64]==bits,(f,row,addr)
    for j in range(224):
        values=struct.unpack_from(">14H",c,184+28*j+4*(j>=196))
        assert values[::2]==(((60+j)&255)*256+5,0xe2,0xe6,0xea,0xee,0x102,0x1fe if part==6 else 0xf2)
        _,a,b,a2,b2,scroll,mask=values[1::2]
        assert a2==a+64 and b2==b+64 and scroll<=255
        if part!=6:assert mask-base==(a&0x1f9e),(f,j,mask,base,a)
print(len(woven)*224,'scanlines checked, strand maps and foil palette match')
prev=None
for f in tunnel:
    c=copper(f)
    # Locate COLOR01..15 after the bitplane pointers.
    offset=c.index(bytes.fromhex("018000000182"))
    colors=struct.unpack_from(">32H",c,offset)[3::2]
    # The brightest point of the palette advances once per PAL tick.
    peak=max(range(15),key=lambda j:sum((colors[j]>>q)&15 for q in (0,4,8)))
    if prev!=None:assert (peak-prev)%15==1,(f,prev,peak)
    prev=peak
print(len(tunnel)-1,'reverse palette steps match')
counts=frame(origin+3220)
print('meter',counts,'origin',origin)
assert counts==(3200,0,3199,0)
