# data/*.bin -> data/*.lz and disk.json. Files that are read while the CPU is busy are packed for speed (LZ), the others with Shrinkler
import sys,os,json,hashlib; from concurrent.futures import ProcessPoolExecutor
D=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,D+'../../../Latent_Amiga500_trackmo/tools'); from lzmain import encode
ORDER='lampmap tints snd0 logo snd1 relief shell inside pool waves waves2 stone cred1 cred2 cred3 cred4'.split()
def one(n):
    b=open(D+f'data/{n}.bin','rb').read(); h=hashlib.md5(b).hexdigest(); p=D+f'data/{n}.lz'; q=D+f'data/{n}.md5'
    if not(os.path.exists(p) and os.path.exists(q) and open(q).read()==h): open(p,'wb').write(encode(b)); open(q,'w').write(h)
    return n,len(b),os.path.getsize(p)
if __name__=='__main__':
    names=[n for n in dict.fromkeys(ORDER) if os.path.exists(D+f'data/{n}.bin')]
    with ProcessPoolExecutor(8) as x: r=list(x.map(one,names))
    for n,a,b in r: print(f'{n:9}{a:8}{b:8}')
    print('all',sum(b for _,_,b in r)); json.dump({'machine':'a1200','main_pack':'lz','opt':'-O2','files':[{'name':n,'path':f'data/{n}.lz','pack':False} for n in names]},open(D+'disk.json','w'),indent=1)
    open(D+'src/sizes.h','w').write('// made by pack.py\n'+''.join(f'#define RAW_{n.upper()} {a}\n' for n,a,_ in r))
