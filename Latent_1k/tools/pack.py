# From Latent_1k:  python tools/pack.py 04_inversion
# Writes the release package 04_inversion/inversion.zip: the 1k, the click-to-start page, both starters, the nfo and a picture. Same input, same zip.
import sys,os,glob,zipfile
d=sys.argv[1].rstrip('/');name=d.split('_',1)[1]
files=[(f,f) for f in('intro.html.br','intro.html','start.cmd','start.py')]+[(os.path.basename(glob.glob(d+'/*.nfo')[0]),)*2,('media/hero_2.jpg','screenshot.jpg')]
with zipfile.ZipFile(f'{d}/{name}.zip','w') as z:
    for f,n in files:
        i=zipfile.ZipInfo(f'{name}/{n}',(2026,12,31,12,0,0));i.create_system=3;i.compress_type=zipfile.ZIP_DEFLATED
        i.external_attr=(0o100755 if n=='start.py' else 0o100644)<<16
        z.writestr(i,open(f'{d}/{f}','rb').read())
print(f'{d}/{name}.zip',os.path.getsize(f'{d}/{name}.zip'),'bytes')
