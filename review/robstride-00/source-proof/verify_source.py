import json, hashlib, struct
from pathlib import Path
import numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TopAbs import TopAbs_SOLID,TopAbs_SHELL,TopAbs_FACE,TopAbs_EDGE,TopAbs_VERTEX
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
HERE=Path(__file__).parent
SRC=HERE/'Edulite_A3.step'
PREP=Path('/Users/julieng/Projects/GRI/worktrees/models-coverage-batch/review/robstride-00/sources/prepared/rs00.stl')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
doc=TDocStd_Document(TCollection_ExtendedString('independent'))
reader=STEPCAFControl_Reader(); reader.SetNameMode(True)
assert reader.ReadFile(str(SRC))==1
assert reader.Transfer(doc)
tool=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
def name(l):
    a=TDataStd_Name()
    return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else ''
def matrix(loc):
    t=loc.Transformation()
    return [[t.Value(i,j) for j in range(1,5)] for i in range(1,4)]
records=[]; candidates=[]
def walk(l,path):
    ref=TDF_Label()
    isref=tool.GetReferredShape_s(l,ref)
    definition=ref if isref else l
    n=name(l); dn=name(definition)
    p=path+[n or dn or str(l.Tag())]
    rec={'path':p,'name':n,'definition_name':dn,'is_reference':isref,'instance_transform':matrix(tool.GetLocation_s(l))}
    records.append(rec)
    if 'RS00' in n or 'RS00' in dn: candidates.append((l,definition,rec))
    seq=TDF_LabelSequence()
    if tool.GetComponents_s(definition,seq,False):
        for i in range(1,seq.Length()+1):walk(seq.Value(i),p)
roots=TDF_LabelSequence();tool.GetFreeShapes(roots)
for i in range(1,roots.Length()+1):walk(roots.Value(i),[])
(HERE/'assembly.json').write_text(json.dumps(records,indent=2))
print(json.dumps([r for _,_,r in candidates],indent=2))
assert sha(SRC)=='1a24c540e9e21a51c3f5e89fa2203010b9b942d7ed791a98eba6c2e06befc972'
selected=[x for x in candidates if x[2]['name']=='RS00-L1']
assert len(selected)==1
shape=tool.GetShape_s(selected[0][0])
def each(s,kind):
    e=TopExp_Explorer(s,kind)
    while e.More():
        yield e.Current()
        e.Next()
counts={k:len(list(each(shape,v))) for k,v in [('solid',TopAbs_SOLID),('shell',TopAbs_SHELL),('face',TopAbs_FACE),('edge_occurrences',TopAbs_EDGE),('vertex_occurrences',TopAbs_VERTEX)]}
box=Bnd_Box(); BRepBndLib.AddOptimal_s(shape,box,False,False)
props=GProp_GProps(); BRepGProp.VolumeProperties_s(shape,props)
BRepMesh_IncrementalMesh(shape,0.02,False,0.1,False)
triangles=[]; faces=[]; locations=[]
for f in each(shape,TopAbs_FACE):
    f=TopoDS.Face(f);loc=TopLoc_Location()
    t=BRep_Tool.Triangulation_s(f,loc)
    assert t is not None
    locations.append(matrix(loc))
    vertices=np.array([[p.X(),p.Y(),p.Z()] for p in [t.Node(i).Transformed(loc.Transformation()) for i in range(1,t.NbNodes()+1)]])
    indices=np.array([t.Triangle(i).Get() for i in range(1,t.NbTriangles()+1)])-1
    triangles.extend(vertices[indices])
    faces.append(t.NbTriangles())
triangles=np.array(triangles)
# STL coordinates are metres encoded float32. Canonical triangle multisets
# disregard face ordering and winding but preserve duplicate multiplicities.
b=PREP.read_bytes(); n=struct.unpack_from('<I',b,80)[0]
assert len(b)==84+50*n
dt=np.dtype([('normal','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')])
prepared=np.frombuffer(b,dt,offset=84,count=n)['v'].copy()
source=(triangles*0.001).astype('<f4')
from collections import Counter
def canonical(a):
    return Counter(tuple(sorted(tuple(float(v) for v in p) for p in tr)) for tr in a)
sc,pc=canonical(source),canonical(prepared)
class BoundsAdapter:
    def Get(self):
        return [box.CornerMin().X(),box.CornerMin().Y(),box.CornerMin().Z(),box.CornerMax().X(),box.CornerMax().Y(),box.CornerMax().Z()]
bounds=BoundsAdapter().Get()
class FixedBounds:
    def Get(self):return bounds
box=FixedBounds()
report={'source_url':'https://media.githubusercontent.com/media/RobStride/EDULITE_A3/088b166cf08ec110c1d6c3af42f0a73468b847cb/hardware/step/Edulite_A3.step','source_sha256':sha(SRC),'source_bytes':SRC.stat().st_size,'prepared_sha256':sha(PREP),'selection':selected[0][2],'root_count':roots.Length(),'named_RS00_candidates':[r for _,_,r in candidates],'topology':counts,'bounds_mm':box.Get(),'volume_mm3':props.Mass(),'shape_transform':matrix(shape.Location()),'unique_face_transforms':list({json.dumps(x) for x in locations}),'meshing':{'absolute_deflection_mm':0.02,'angular_deflection_rad':0.1,'relative':False,'parallel':False},'faces_tessellated':len(faces),'triangles_source':len(source),'triangles_prepared':n,'exact_float32_triangle_multiset_match':sc==pc,'source_only_triangles':sum((sc-pc).values()),'prepared_only_triangles':sum((pc-sc).values()),'mesh_bounds_mm':[triangles.min(axis=(0,1)).tolist(),triangles.max(axis=(0,1)).tolist()],'zero_area_prepared':int((np.linalg.norm(np.cross(prepared[:,1]-prepared[:,0],prepared[:,2]-prepared[:,0]),axis=1)==0).sum())}
(HERE/'verification.json').write_text(json.dumps(report,indent=2))
np.save(HERE/'source_triangles_mm.npy',triangles)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
fig=plt.figure(figsize=(16,10))
for i,(title,elev,azim) in enumerate([('Oblique output',25,35),('Rear connector',-25,215),('Output face',90,-90),('Side profile',0,0)]):
    ax=fig.add_subplot(2,2,i+1,projection='3d')
    coll=Poly3DCollection(triangles,linewidth=0,rasterized=True)
    norms=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    norms/=np.maximum(np.linalg.norm(norms,axis=1)[:,None],1e-20)
    shade=0.3+0.65*np.abs(norms@np.array([.35,.45,.82]))
    coll.set_facecolor(plt.cm.Greys_r(shade))
    ax.add_collection3d(coll)
    lo=triangles.min(axis=(0,1));hi=triangles.max(axis=(0,1));mid=(lo+hi)/2;r=max(hi-lo)/2
    ax.set(xlim=(mid[0]-r,mid[0]+r),ylim=(mid[1]-r,mid[1]+r),zlim=(mid[2]-r,mid[2]+r),xlabel='X mm',ylabel='Y mm',zlabel='Z mm',title=title)
    ax.set_box_aspect((1,1,1));ax.view_init(elev,azim)
fig.suptitle('INDEPENDENT pinned supplier STEP → XCAF RS00-L1 (all 297 faces)\nNo prepared STL used for these views')
fig.tight_layout();fig.savefig(HERE/'source-views.png',dpi=160)
print(json.dumps(report,indent=2))
