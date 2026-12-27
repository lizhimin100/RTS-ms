import bpy,numpy as np
from mathutils import Vector,Matrix,Euler
from math import radians
def lin(c):return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
pal={'ink':'16120F','strap':'412922','boot':'58382B','oak':'8F5434','hide':'AE7042','skin':'DE9966','beard':'522F22','felt':'333845','hem':'5E5660','linen':'C9B899','iron':'445368','mail':'293240','steel':'8294A3','edge':'C1CFD4','blade':'A4BACA','team':'305DA5','team_trim':'D9B55C'}
mats={}
def palette():
 for n,m,r in [('Forged',.78,.35),('Hide_Oak',.025,.58),('Matte',0,.84),('team',0,.79),('team_trim',.32,.48),('主体_透明',.12,.21),('主体',.08,.54),('自发光',.05,.24)]:
  if n in bpy.data.materials:mats[n]=bpy.data.materials[n];continue
  ma=bpy.data.materials.new(n);ma.use_nodes=True;t=ma.node_tree;s=t.nodes.get('Principled BSDF')
  s.inputs['Metallic'].default_value=m;s.inputs['Roughness'].default_value=r
  if n in pal:
   s.inputs['Base Color'].default_value=lin(pal[n]);ma.diffuse_color=lin(pal[n])
  else:
   node=t.nodes.new('ShaderNodeVertexColor');node.layer_name='Enamel';node.location=(-420,220)
   t.links.new(node.outputs[0],s.inputs['Base Color'])
  mats[n]=ma
def mat(k):return k if k in mats else 'Forged' if k in ['iron','steel','mail','edge','blade'] else 'Hide_Oak' if k in ['boot','strap','oak','hide'] else 'Matte'
class Piece:
 def __init__(self,n,c,b):
  self.n=n;self.c=c;self.b=b;self.v=[];self.f=[];self.ks=[];self.w=[];self.pivot=Vector((0,0,0));self.R=Matrix.Identity(3)
 def transform(self,p,ang=(0,0,0)):
  self.pivot=Vector(p);self.R=Euler(tuple(map(radians,ang))).to_matrix()
 def solid(self,rings,k,sharp=False):
  n=len(rings[0]);start=len(self.v)
  def face(idx,color):
   self.f.append(idx);self.ks.append(color)
  for row in rings:
   self.v.extend([self.pivot+self.R@Vector(z) for z in row]);self.w.extend([self.b]*n)
  face(list(reversed(range(start,start+n))),k if isinstance(k,str) else k[0])
  for j in range(len(rings)-1):
   o=start+j*n
   for i in range(n):
    h=(i+1)%n;col=k if isinstance(k,str) else k[j+1]
    face([o+i,o+h,o+h+n,o+i+n],col if isinstance(col,str) else col[i%len(col)])
  face(list(range(len(self.v)-n,len(self.v))),k if isinstance(k,str) else k[-1])
 def loft(self,x,y,levels,k,c=.04):
  rings=[]
  for row in levels:
   z,w,d,*off=row;u=w/2;v=d/2;a=min(c,u*.7,v*.7);dx,dy=(off+[0,0])[:2]
   pts=[(-u+a,-v),(u-a,-v),(u,-v+a),(u,v-a),(u-a,v),(-u+a,v),(-u,v-a),(-u,-v+a)] if a else [(-u,-v),(u,-v),(u,v),(-u,v)]
   rings.append([(x+dx+i,y+dy+j,z) for i,j in pts])
  self.solid(rings,k)
 def box(self,x,y,z,w,d,h,k,c=0,e=0):
  lo=z-h/2;hi=z+h/2
  self.loft(x,y,[(lo,w-2*e,d-2*e),(lo+e,w,d),(hi-e,w,d),(hi,w-2*e,d-2*e)] if e else [(lo,w,d),(hi,w,d)],k,c)
 def badge(self,pts,y,d,k,bevel=0):
  if sum(x*z1-z*x1 for (x,z),(x1,z1) in zip(pts,pts[1:]+pts[:1]))>0:pts=pts[::-1]
  x0,z0=np.mean(pts,0)
  def row(y,f):return [(x0+(x-x0)*f,y,z0+(z-z0)*f) for x,z in pts]
  self.solid([row(y,1),row(y+d,1)] if not bevel else [row(y,1),row(y+d-bevel,1),row(y+d,.92)],k)
 def finish(self):
  me=bpy.data.meshes.new(self.n);me.from_pydata(self.v,[],self.f);me.update()
  ob=bpy.data.objects.new(self.n,me);self.c.objects.link(ob)
  keys=list(dict.fromkeys(map(mat,self.ks)))
  for name in keys:me.materials.append(mats[name])
  colors=me.color_attributes.new(name='Enamel',type='FLOAT_COLOR',domain='CORNER')
  for face,k in zip(me.polygons,self.ks):
   face.material_index=keys.index(mat(k));face.use_smooth=True
   for l in face.loop_indices:colors.data[l].color=lin(pal[k])
  # Area weighting confines the highlight to narrow chamfers
  norm=[Vector((0,0,0)) for v in self.v]
  for f in me.polygons:
   for i in f.vertices:norm[i]+=f.normal*f.area**1.3
  me.normals_split_custom_set([(norm[me.loops[l].vertex_index].normalized()*.68+f.normal*.32).normalized() if .16<f.normal.dot(norm[me.loops[l].vertex_index].normalized())<.91 else f.normal for f in me.polygons for l in f.loop_indices])
  for bone in sorted(set(self.w)):
   g=ob.vertex_groups.new(name=bone);g.add([i for i,k in enumerate(self.w) if k==bone],1.,'REPLACE')
  mod=ob.modifiers.new('Skin','ARMATURE');mod.object=D;ob.parent=D
  ob['socket_groups']=', '.join(sorted(set(self.w)))
  return ob
