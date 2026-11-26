import re,json
L=open('/tmp/hd.txt').read().split('\n')
R=[(140,565),(565,3690),(3690,5480),(5480,9845),(9845,11852),(11852,15760),(15760,20137),(20137,24210)]
def page(e,y):
    if e>=8 or y<=0: return None
    a,b=R[e]
    for i in list(range(a,b))+list(range(140,24210)):
        if re.match(r'\s*(c\.\s*)?%d\b'%y,L[i]):
            for j in range(i,min(i+400,len(L))):
                m=re.match(r'\[(\d+)\]\s*$',L[j].strip())
                if m: return int(m.group(1))
            return None
ev=[]
for fn,ess in (('eventos.tsv',1),('add1.tsv',0),('add2.tsv',0),('add3.tsv',0)):
    for ln in open(fn):
        if not ln.strip():continue
        f=ln.rstrip('\n').split('\t');e,lab,y,t,tx,ic=f[:6];e=int(e);y=int(y);src=f[6] if len(f)>6 else ''
        pg=page(e,y)
        ev.append([e,lab,t,tx,ic,pg,y,ess,src])
ev.sort(key=lambda x:(x[6],x[0]))
json.dump(ev,open('ev.json','w'),ensure_ascii=False)
print(len(ev),'eventos')
