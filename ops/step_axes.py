"""Reach of a STEP arm read from its own joint axes (no joints in the file). Step 1: python ops/step_axes.py KEY...

Every joint bore is a cylinder shared by two neighbouring parts; this writes the cylinder axes per solid to OUT/ax/KEY.json.
Step 2 is ops/step_reach.py. Needs cadquery-ocp in a separate environment (uv pip install cadquery-ocp numpy)."""
import sys,json,zipfile,tempfile,os
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID,TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
def run(path,member=None):
    if path.endswith('.zip'):
        d=tempfile.mkdtemp(); z=zipfile.ZipFile(path); p=os.path.join(d,'a.step'); open(p,'wb').write(z.read(member)); path=p
    r=STEPControl_Reader(); assert int(r.ReadFile(path))==1 or True; r.TransferRoots(); s=r.OneShape(); out=[]
    ex=TopExp_Explorer(s,TopAbs_SOLID)
    while ex.More():
        so=ex.Current(); b=Bnd_Box(); BRepBndLib.Add_s(so,b,False); p0,p1=b.CornerMin(),b.CornerMax(); bb=[p0.X(),p0.Y(),p0.Z(),p1.X(),p1.Y(),p1.Z()]; ax={}
        fx=TopExp_Explorer(so,TopAbs_FACE)
        while fx.More():
            f=TopoDS.Face(fx.Current()); a=BRepAdaptor_Surface(f)
            if a.GetType()==GeomAbs_Cylinder:
                c=a.Cylinder(); rr=c.Radius()
                if rr>=8:
                    d=c.Axis().Direction(); p=c.Axis().Location(); g=GProp_GProps(); BRepGProp.SurfaceProperties_s(f,g)
                    ax.setdefault((round(d.X(),4),round(d.Y(),4),round(d.Z(),4),round(p.X(),2),round(p.Y(),2),round(p.Z(),2),round(rr,2)),0)
                    ax[(round(d.X(),4),round(d.Y(),4),round(d.Z(),4),round(p.X(),2),round(p.Y(),2),round(p.Z(),2),round(rr,2))]+=g.Mass()
            fx.Next()
        out.append({'bb':[round(x,1) for x in bb],'axes':[[*k,round(v)] for k,v in ax.items()]}); ex.Next()
    return out
if __name__=='__main__':
    H='/Users/julieng/.local/share/gri-models/maker-cad/'; d={e['gri']:e for e in json.load(open(H+'catalog_auto.json'))}
    os.makedirs('/tmp/ocp/ax',exist_ok=True)
    for k in sys.argv[1:]:
        o=f'/tmp/ocp/ax/{k}.json'
        if os.path.exists(o): continue
        e=d[k]
        try: r=run(e['src'][5:],(e['opts'].get('step') or {}).get('member')); json.dump(r,open(o,'w')); print(k,len(r),flush=True)
        except Exception as x: print(k,'ERR',type(x).__name__,str(x)[:100],flush=True)
