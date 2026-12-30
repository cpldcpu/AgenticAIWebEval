import numpy as np, re, sys
from PIL import Image, ImageDraw, ImageFont
N=sys.argv[1]; out='o/'
TEXT=(f"{N} SPRITES!     SAME CURVE, SAME SPEED, SAME 360 FRAMES, SAME 520 ST...     "
"AN COOL WROTE: YOU CAN'T BEAT THIS!     HERE IS A TRY.     "
"16 X 16 DOTS, 2 BITPLANES, 50 FPS, 512 KB. EVERY PICTURE IS DRAWN WITHIN ONE FRAME.     "
"THE TRICK: YOUR CURVE LOOKS THE SAME FORWARDS AND BACKWARDS. AFTER A HALF TURN OF THE SCREEN, FRAME 90 + T IS FRAME 90 - T.     "
"SO 91 STORED FRAMES ARE ENOUGH, AND EACH ONE IS USED IN FOUR WAYS.     THE BALL HAS ITS LIGHT IN THE MIDDLE, OR THIS WOULD NOT WORK.     "
"RESPECT TO AN COOL, THE CAREBEARS, LEONARD, PHANTOM, GWEN, ULM, SOTE AND SECTOR ONE!     "
"CODE AND MUSIC: CLAUDE OPUS 5.6 FOR LATENT AND CPLDCPU, DECEMBER 2026.     SPACE = RESET     YOUR TURN AGAIN...")
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',10)
w=int(F.getlength(TEXT)); W=(w+20*16+16+15)//16*16
im=Image.new('1',(W+16,8)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((0,-2),TEXT,1,font=F); a=np.array(im).astype(np.uint8)
print('text',w,'px, words a row',(W+16)//16,'rows',np.nonzero(a.any(1))[0]); assert (W+16)//16*8<=4000*1
p=np.packbits(a,axis=1); p.tofile(out+'strip.bin')
big=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',168); bi=Image.new('1',(320,192)); bd=ImageDraw.Draw(bi); bd.fontmode='1'
bb=bd.textbbox((0,0),N,font=big); bd.text(((320-(bb[2]-bb[0]))//2-bb[0],(191-(bb[3]-bb[1]))//2-bb[1]),N,1,font=big)
b=np.array(bi).astype(np.uint8); ys=np.nonzero(b.any(1))[0]; y0,y1=ys[0],ys[-1]+1; np.packbits(b[y0:y1],axis=1).tofile(out+'logo.bin')
open(out+'as.inc','w').write(f'\t.equ STRIDE,{(W+16)//8}\n\t.equ STRIPW,{W//16}\n\t.equ LOGOY,{y0}\n\t.equ LOGOH,{y1-y0}\n')
