"""sheet.py frame...: the inspected frames on one sheet, check/a.png"""
import sys
from PIL import Image
f=sys.argv[1:]; S=Image.new('RGB',(1640,350*((len(f)+3)//4)))
for i,n in enumerate(f): S.paste(Image.open('11_slower/check/inspect/slower_f%s.png'%n.zfill(5)).convert('RGB').resize((410,330)),(i%4*410,i//4*350))
S.save('11_slower/check/a.png')
