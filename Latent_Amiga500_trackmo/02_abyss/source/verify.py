"""Check the release disk, deadlines, texture rows and decoded memory while live."""
from pathlib import Path
import struct,hashlib,json
from PIL import Image
import numpy as np
base=Path(__file__).resolve().parents[1]
disk=(base/'abyss.adf').read_bytes()
assert len(disk)==901120
release_hash='cc5bff1cdee35b11147fdd51d50fbb3bde056f60399a5b2a0ff9b23199d714fb'
if hashlib.sha256(disk).hexdigest()!=release_hash:
    assert disk==(base/'build/abyss.adf').read_bytes(), 'unknown release or stale build'
table=1024+struct.unpack_from('>I',disk,1028)[0]
assert disk[table:table+6]==b'LTFT\0\x09'
for i,entry in enumerate(json.loads((base/'source/disk.json').read_text())['files'],1):
    offset,size,raw,packed=struct.unpack_from('>IIIH',disk,table+12+16*i)
    src=(base/'source'/entry['path']).read_bytes()
    assert raw==len(src) and offset%512==0 and offset+size<=len(disk)
    if not packed:assert disk[offset:offset+size]==src
s=sum(struct.unpack('>256I',disk[:1024]))
while s>>32:s=(s&0xffffffff)+(s>>32)
assert s==0xffffffff
def expand(src):
    out=bytearray()
    i=0
    while i<len(src):
        tag=src[i]
        i+=1
        if tag<128:
            out.extend(src[i:i+1+tag])
            i+=1+tag
        else:
            d=int.from_bytes(src[i:i+2],'big')
            i+=2
            for _ in range(tag-124):out.append(out[-d])
    return out
def dump(f,bank='slow'):
    return (base/f'check/inspect/abyss_release_d{f:05}_{bank}.bin').read_bytes()
slow=dump(9000)
m=struct.unpack_from('>4H',slow,slow.index(b'DIVE')+4)
w=struct.unpack_from('>20H',slow,slow.index(b'DBG!')+4)
print('Meter',m,'end lines',w[2:11],'late frames',w[11],'ready times',w[12:16]+w[17:20],'disk retries',w[16])
assert m==(8064,0,8063,0)
assert w[:2]==(1,8) and all(0<x<312 for x in w[2:11]) and w[11]==0
assert all(0<a<b for a,b in zip(w[12:16]+w[17:20],(896,1792,3584,5376,2688,4480,5936)))
for name,frame,bank in [('surface',1750,'chip'),('reef',2590,'chip'),('shoal',2590,'slow'),
                        ('maps',3450,'slow'),('city',4480,'chip'),('glass',5350,'slow'),
                        ('whale',6200,'chip'),('lens',6700,'slow')]:
    data=(base/f'source/data/{name}.bin').read_bytes()
    if name in ('surface','city','whale','glass'):data=expand(data)
    print(name,len(data),'bytes match at',hex(dump(frame,bank).index(data)))
for f in (3450,3660,3980,6580,6700):
    im=np.asarray(Image.open(base/f'check/inspect/abyss_release_f{f:05}.png').convert('RGB'))
    groups=im[76:460,36:644].reshape(48,8,608,3)
    assert np.all(groups==groups[:,0:1]),f
    assert np.count_nonzero(groups)>80000,f
print('5 copper frames each pass 48 row checks')
s=dump(1220)
print('Show origin',1221-struct.unpack_from('>H',s,s.index(b'DIVE')+4)[0])
print('All 8064 fields submitted, on time and loaded.')
