"""Reach from joint axes, step 2 (after ops/step_axes.py): writes acc.json with the arms proven by their own drawing dimensions.

Accepted only when shoulder offset + upper arm + forearm (or the two SCARA links) equal the maker's reach within 0.1 % AND the
offset and upper arm are round drawing dimensions (multiples of 5 mm). Among many possible axis combinations a loose match can
be chance; both conditions together keep that out."""
import json,os,sys,math,itertools
H='/Users/julieng/.local/share/gri-models/maker-cad/'; D={e['gri']:e for e in json.load(open(H+'catalog_auto.json'))}
def axes(sol):
    """axes per main direction shared by >=2 solids: {i: [(p,q,area,nsolids)]}"""
    out={}
    for n,s in enumerate(sol):
        for x,y,z,px,py,pz,R,a in s['axes']:
            v=(x,y,z); i=max(range(3),key=lambda j:abs(v[j]))
            if abs(v[i])<.9995: continue
            c=[c for j,c in enumerate((px,py,pz)) if j!=i]
            for e in out.setdefault(i,[]):
                if math.dist(e['c'],c)<1.2: e['a']+=a; e['s'].add(n); break
            else: out[i].append({'c':c,'a':a,'s':{n}})
    return out
def solve(k):
    sol=json.load(open(f'/tmp/ocp/ax/{k}.json')); fig=D[k]['opts']['size_check']['figure_mm']; ax=axes(sol); best=[]
    for up in range(3):
        vert=sorted([e for e in ax.get(up,[]) if len(e['s'])>=2],key=lambda e:-e['a'])[:2]
        # SCARA: three vertical shared axes
        vs=sorted([e for e in ax.get(up,[]) if len(e['s'])>=2],key=lambda e:-e['a'])[:5]
        for lat in range(3):
            if lat==up: continue
            L=sorted([e for e in ax.get(lat,[]) if len(e['s'])>=2],key=lambda e:-e['a'])[:6]
            rest=[j for j in range(3) if j!=lat]; ui=rest.index(up); hi=1-ui; h=rest[hi]
            for v in vert:
                vr=[j for j in range(3) if j!=up]; h0=v['c'][vr.index(h)]
                for a,b,c in itertools.permutations(L,3):
                    A,B,C=a['c'],b['c'],c['c']
                    l1,l2=math.dist(A,B),math.dist(B,C); off=abs(A[hi]-h0)
                    if l1<.2*fig or l2<.2*fig or off>.35*fig or not .5<l1/l2<2: continue
                    r=off+l1+l2; best.append((abs(r-fig)/fig,r,'six-axis',[round(off,1),round(l1,1),round(l2,1)],up,lat,a['a']+b['a']+c['a']))
        for a,b,c in itertools.permutations(vs,3):
            l1,l2=math.dist(a['c'],b['c']),math.dist(b['c'],c['c'])
            if min(l1,l2)<.2*fig or l1<l2*.4: continue
            best.append((abs(l1+l2-fig)/fig,l1+l2,'scara',[round(l1,1),round(l2,1)],up,None,a['a']+b['a']+c['a']))
    return fig,sorted(best,key=lambda b:b[0]),len(best)
import glob
rnd=lambda v,m=5:abs(v/m-round(v/m))*m<=.11
acc={};rej=[]
for p in sorted(glob.glob('/tmp/ocp/ax/*.json')):
    k=os.path.basename(p)[:-5]; f,b,n=solve(k)
    # drawing-exact only: within 0.1 % AND shoulder offset and upper arm are round drawing dimensions
    g=[x for x in b if x[0]<=.001 and rnd(x[3][0]) and (len(x[3])<3 or rnd(x[3][1])) and (len(x[3])==3 or rnd(x[3][1],1))]
    g.sort(key=lambda x:-x[6])
    if g: acc[k]={'fig':f,'reach':round(g[0][1],1),'kind':g[0][2],'dims':g[0][3],'up':g[0][4],'lat':g[0][5],'alts':len({tuple(x[3]) for x in g}),'n':n}
    else: rej.append(k)
json.dump(acc,open('/tmp/ocp/acc.json','w'),indent=1)
for k,v in acc.items(): print(k,v['fig'],v['reach'],v['kind'],v['dims'],'up',v['up'],'lat',v['lat'],'alts',v['alts'])
print(len(acc),'REJ',rej)
