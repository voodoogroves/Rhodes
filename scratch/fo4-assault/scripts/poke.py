"""Fault finding: does the suit poke through the raised outer side plate of the left leg? Standard library.

  python3 -I poke.py FRAMELEFTLEG.nif SUIT.nif

Rays along x over the plate (the largest loose part; 34 triangles, 2,176 once cut finer) against the suit mesh: counts sample points where
the suit surface is further out than the plate's inner face, and the deepest. Game-derived inputs: keep them out of git."""
import sys,math; sys.path.insert(0,'/home/deck/Repos/Rhodes/scripts/nif')
import nifpreview as n
def ray_x(V,tris,y,z):
    xs=[]
    for tr in tris:
        a,b,c=(V[i] for i in tr)
        d=(b[1]-a[1])*(c[2]-a[2])-(c[1]-a[1])*(b[2]-a[2])
        if abs(d)<1e-9: continue
        u=((y-a[1])*(c[2]-a[2])-(c[1]-a[1])*(z-a[2]))/d
        v=((b[1]-a[1])*(z-a[2])-(y-a[1])*(b[2]-a[2]))/d
        if u>=-1e-6 and v>=-1e-6 and u+v<=1+1e-6: xs.append(a[0]+u*(b[0]-a[0])+v*(c[0]-a[0]))
    return xs
def measure(leg_nif, suit_nif):
    sn=n.Nif(suit_nif); sv=[v for s in sn.shapes() for v in s['verts']]
    st=[t for s in sn.shapes() for t in s['tris']]
    # only the left leg's suit triangles (x<0, z<-45)
    base=0; trs=[]
    off=0
    for s in sn.shapes():
        for t in s['tris']:
            if all(s['verts'][i][0]<2 and s['verts'][i][2]<-45 for i in t): trs.append(tuple(s['verts'][i] for i in t))
        off+=len(s['verts'])
    ln=n.Nif(leg_nif); parts=n.all_parts(ln); V=list(ln.shapes())[0]['verts']
    plate=max((t for sh,t in parts if len(t) in (34,544,2176)), key=len)      # the raised outer side plate (34 triangles, 544 once cut finer)
    pts=[V[i] for tr in plate for i in tr]
    ys=[p[1] for p in pts]; zs=[p[2] for p in pts]
    pokes=[]
    for iy in range(11):
        for iz in range(25):
            y=min(ys)+(max(ys)-min(ys))*iy/10; z=min(zs)+(max(zs)-min(zs))*iz/24
            px=ray_x(V,plate,y,z)
            if not px: continue
            pxi=max(px)                       # the plate's inner face (the one nearest the leg)
            sx=[]
            for t in trs:
                a,b,c=t
                d=(b[1]-a[1])*(c[2]-a[2])-(c[1]-a[1])*(b[2]-a[2])
                if abs(d)<1e-9: continue
                u=((y-a[1])*(c[2]-a[2])-(c[1]-a[1])*(z-a[2]))/d
                v=((b[1]-a[1])*(z-a[2])-(y-a[1])*(b[2]-a[2]))/d
                if u>=-1e-6 and v>=-1e-6 and u+v<=1+1e-6: sx.append(a[0]+u*(b[0]-a[0])+v*(c[0]-a[0]))
            if sx:
                pokes.append((pxi-min(sx),y,z))     # >0: the suit surface is further out than the plate's inner face
    bad=[p for p in pokes if p[0]>0]
    return len(pokes),len(bad),(max(p[0] for p in pokes) if pokes else 0),sorted(pokes,reverse=True)[:3]
if __name__=='__main__':
    total,bad,mx,top=measure(sys.argv[1],sys.argv[2])
    print('outer side plate (part 16) sample points over the suit: %d; suit pokes through the plate at %d of them; deepest %.2f'%(total,bad,mx))
    for p in top: print('   poke %.2f at y %.1f z %.1f'%p)
