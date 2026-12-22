# Glass Current, 80 bars, 125 bpm. 16 steps per bar.
pcm=[]
def sample(x):
    assert len(x)%2==0
    start=len(pcm)
    pcm.extend(np.int8(119*x/np.max(abs(x))).tolist())
    return start,len(x)//2
tau=2*np.pi
t=np.arange(128)*tau/128
bass=sample(np.tanh(1.7*np.sin(t)+.52*np.sin(2*t)+.21*np.sin(4*t)))
t=np.arange(32)*tau/32
lead=sample(np.sin(t)+.37*np.sin(t*2)+.18*np.cos(t*5))
t=np.arange(1024)*tau/1024
pads=[sample(sum(np.sin(t*i)+.23*np.sin(t*i*2+.6) for i in chord)) for chord in [(8,10,12,15),(10,12,15,18)]]
rng=np.random.default_rng(16)
t=np.arange(3200)/12000
noise=rng.normal(size=len(t))
kick=sample(np.tanh(2.4*np.sin(tau*(49*t+4*(1-np.exp(-65*t))))*np.exp(-15*t))+.24*noise*np.exp(-290*t))
snare=sample(np.tanh((1.2*noise+np.sin(1180*t)*np.exp(-25*t))*np.exp(-16*t)))
hat=sample((np.diff(noise)[:900]*np.exp(-55*t[:900])))
pcm.extend([0]*4)
table('samples',pcm,'s8')
events=[]
def play(inst,n,v,period=None):
    events.extend([*inst,period or round(3546895/(440*2**((n-69)/12)*inst[1]*2)),256+v])
def hold(v):events.extend([0,0,0,v])
for bar in range(80):
    section=sum(bar>=k for k in (8,20,36,44,56,60,70))
    progression=[[38,34,41,36],[38,38,34,36],[34,36,38,33],[43,34,38,36]][[0,1,2,0,3,2,0,3][section]]
    n=progression[bar%4]
    minor=n in (38,43,33)
    notes=[0,3 if minor else 4,7,10 if minor else 11,12,15 if minor else 16,19]
    busy=section in (1,2,4,6)
    for i in range(16):
        if i in ([0,3,6,8,10,14] if busy else [0,6,10]):
            play(bass,n+(12 if i in (3,10) else 0),28 if bar>=4 else 12)
        else: hold(15 if bar>=4 and i not in (5,7,13,15) else 0)
        if i==0:play(pads[minor],n,37,round(3546895*(10 if minor else 8)/(440*2**((n+12-69)/12)*1024)))
        else:hold(30+i//2)
        phrase=[[2,4,5,4,1,2,4,2],[6,5,4,2,1,2,0,1],[0,2,4,5,6,4,2,1]][(bar//2+section)%3]
        if busy or i%2==0:
            k=phrase[(i if busy else i//2)%8]
            play(lead,n+24+notes[k],29 if i%2==0 else 14)
        else:hold(12)
        if bar<4 or section==5:hold(0)
        elif i%8==4 or (bar%8==7 and i in (13,15)):play(snare,0,46,296)
        elif i%8==0 or (busy and i in (3,11)):play(kick,0,50,296)
        elif i%2==0 or busy:play(hat,0,40 if i%2==0 else 23,249)
        else:hold(0)
table('score',events)


