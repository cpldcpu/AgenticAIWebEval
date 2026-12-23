# both.sh frame...: the built disk with Kickstart 1.3 and with the website's KickSlopStart
F=$(IFS=,; echo "$*")
for r in D:/Emulators/WinUAE/ROMs/KICK13.ROM "$(cygpath -m ../site/amiga/kickslopstart.rom)"; do
 CAP_SET='AGNUS.REVISION=OCS' AMIGA_ROM="$r" node ../Latent_Amiga500_40k/tools/capture.mjs 11_slower inspect $F >/dev/null; echo "$(basename $r)"; python 11_slower/tools/dbgshow.py | tail -1; python 11_slower/tools/sheet.py "$@"; cp 11_slower/check/a.png "11_slower/check/a_$(basename $r .ROM).png"
 python - <<'P'
import glob,struct
s=open(sorted(glob.glob('11_slower/check/inspect/slower_d*slow.bin'))[-1],'rb').read(); c=open(sorted(glob.glob('11_slower/check/inspect/slower_d*chip.bin'))[-1],'rb').read()
for d in (s,c):
    a=-1
    while (a:=d.find(b'DBG!',a+1))>=0:
        v=struct.unpack('>128H',d[a:a+256]); sp=v[93]<<16|v[94]
        if v[6] and sp:
            m,o=(s,sp-0xc00000) if sp>=0xc00000 else (c,sp); lo=((sp-14336)&~7)+11264-(sp-o); n=0
            while m[lo+n*4:lo+n*4+4]==bytes.fromhex('51ac51ac'): n+=1
            print('stack pointer',hex(sp),'bytes never reached:',n*4,'of',o-lo-64)
P
done
