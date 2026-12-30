# compares the screens in RAM with the reference (all balls ORed) for a whole loop, and reads the meter
# Usage, after mk.sh: python3 verify.py 420 400 760   (first and last captured frame)
import subprocess,struct,sys,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); DEMO=os.path.basename(os.path.dirname(os.path.dirname(HERE)))
N=sys.argv[1]; a,b=int(sys.argv[2]),int(sys.argv[3]); os.chdir(os.path.join(HERE,'../../..')); O=HERE+'/o/'
nm={l.split()[2]:int(l.split()[0],16) for l in subprocess.run(['m68k-linux-gnu-nm',O+'body.elf'],capture_output=True,text=True).stdout.splitlines()}
ref=np.fromfile(O+'ref.bin','>u4').reshape(360,191,20); mp={l.split()[1].split(',')[0]:int(l.split(',')[1]) for l in open(O+'map.inc')}
seen=set();bad=0;idle=[]
for s in range(a,b,60):
    fr=list(range(s,min(s+60,b))); subprocess.run(['node','tools/capture.mjs',DEMO,'dump',','.join(map(str,fr))],stdout=subprocess.DEVNULL,check=True)
    for f in fr:
        p=f'{DEMO}/check/s{N}_d{f:05d}_ram.bin'; d=open(p,'rb').read(); os.remove(p); g=lambda n:struct.unpack('>H',d[nm[n]:nm[n]+2])[0]
        t=(g('idx')-1)%360; back=struct.unpack('>I',d[nm['back']:nm['back']+4])[0]; front=mp['SCR0']+mp['SCR1']-back
        x=np.frombuffer(d[front:front+191*160],'>u4').reshape(191,40)[:,::2]; n=int((x!=ref[t]).sum()); seen.add(t); bad+=n>0
        if n and bad<6: print('capture',f,'frame',t,'wrong long words',n)
    m=struct.unpack('>4H',d[nm['meter']+4:nm['meter']+12])
print(len(seen),'of 360 frames compared, wrong pictures:',bad,'| drawn',m[0],'late',m[1],'music',m[2],'| least free time',g('minidle')*24,'cycles at frame',(g('minat')-1)%360)
