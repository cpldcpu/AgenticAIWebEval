import re,sys
s=open(sys.argv[1],encoding='latin1',newline='').read().replace('\r','')
d=0
for c in s:
    d+=(c=='\xab')-(c=='\xbb')
    if d not in(0,1): sys.exit('nested or unbalanced alternatives: the page would be broken')
if d: sys.exit('unbalanced alternatives')
# drop comments and layout newlines, keep the ones after "300 es"
s=re.sub(r'\n\s*//.*','',s); s=re.sub(r'(300 es)\n','\\1\x01',s); s=re.sub(r'\n\s*','',s); s=s.replace('\x01','\n')
def m(t,p): return re.sub(r'(?<![\w.$@])([a-zA-Z_$])(?![\w$@])',lambda q:'@'+p+q[1]+'@',t)
i=s.index('<script>')+8; pre,body=s[:i],s[i:].replace('</script>','')
pre=re.sub(r'\bid=(\w)\b',r'id=@J\1@',pre)
o=''
for k,x in enumerate(body.split('`')):
    if k%2==0:o+=m(x,'J')
    elif x.startswith('#v'):
        a,b=x.split('\n',1); o+='`'+a+'\n'+m(b,'G')+'`'
    else:o+='`'+x+'`'
open(sys.argv[2],'w',encoding='latin1',newline='').write(pre+o+'</script>')
