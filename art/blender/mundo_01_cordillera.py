import bpy, math, json, os, random
from mathutils import Vector
from math import sin, cos, pi
os.makedirs("assets/models/raw",exist_ok=True); os.makedirs("assets/models/preview",exist_ok=True); os.makedirs("assets/tracks",exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def material(n,c,r=.8,m=0):
 a=bpy.data.materials.new(n); a.diffuse_color=(*c,1); a.use_nodes=True; p=a.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value=(*c,1); p.inputs["Roughness"].default_value=r; p.inputs["Metallic"].default_value=m; return a
snow=material("Nieve azul hielo",(.68,.83,.94)); powder=material("Nieve polvo",(.94,.98,1)); ice=material("Hielo turquesa",(.16,.53,.68),.28); pine=material("Pino",(.035,.19,.12)); wood=material("Tronco",(.20,.10,.05)); rock=material("Roca andina",(.24,.31,.38)); orange=material("Señal naranja",(1,.22,.025),.5); metal=material("Metal",(.07,.11,.16),.4,.45)
# Pista abierta de descenso, con cambios de dirección, no ovalada.
A=[(-2,42,82),(-8,39,70),(-17,35,58),(-20,31,45),(-13,27,33),(1,23,23),(13,20,12),(18,17,0),(12,14,-13),(0,11,-25),(-13,8,-37),(-17,6,-49),(-8,4,-61),(7,2,-73),(18,0,-86),(13,-2,-99),(0,-4,-112),(-14,-6,-124),(-19,-8,-137),(-8,-10,-150),(8,-12,-164),(18,-14,-178),(9,-16,-192),(-7,-18,-205),(-15,-20,-219),(-4,-22,-233),(11,-24,-247),(16,-26,-261),(4,-28,-275),(-9,-30,-289),(0,-32,-304)]
def cat(a,b,c,d,t): return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
P=[]
for i in range(len(A)-1):
 a,b,c,d=[Vector(A[k]) for k in (max(0,i-1),i,i+1,min(len(A)-1,i+2))]
 for j in range(12): P.append(cat(a,b,c,d,j/12))
P.append(Vector(A[-1])); n=len(P)
def bump(t,c,w,h):
 q=abs(t-c)/w
 return h*(.5+.5*cos(pi*q)) if q<1 else 0
for i,p in enumerate(P):
 t=i/(n-1); p.y+=bump(t,.23,.032,3.8)+bump(t,.53,.028,4.6)+bump(t,.79,.03,3.5)
verts=[]; faces=[]; across=12
for i,p in enumerate(P):
 tangent=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); side=Vector((tangent.z,0,-tangent.x)).normalized(); t=i/(n-1)
 for j in range(across+1):
  u=2*j/across-1; q=p+side*(u*(24+2.0*sin(t*8*pi))*.5); q.y+=.10*sin(t*13*pi)*u*3.9; verts.append(tuple(q))
flight_ranges=[(.216,.244),(.516,.544),(.776,.804)]
for i in range(n-1):
 mid=(i+.5)/(n-1)
 if any(lo<=mid<=hi for lo,hi in flight_ranges): continue
 for j in range(across):
  a=i*(across+1)+j; faces.append((a,a+across+1,a+across+2,a+1))
me=bpy.data.meshes.new("Malla continua"); me.from_pydata(verts,[],faces); me.materials.append(snow); me.update()
road=bpy.data.objects.new("PISTA 01 — descenso serpenteante",me); bpy.context.collection.objects.link(road)
for f in me.polygons:f.use_smooth=True
s=road.modifiers.new("Espesor","SOLIDIFY"); s.thickness=.3
b=road.modifiers.new("Bordes suaves","BEVEL"); b.width=.1; b.segments=2
def curve(name,coords,bevel,mat):
 c=bpy.data.curves.new(name,"CURVE"); c.dimensions="3D"; c.bevel_depth=bevel; c.bevel_resolution=3; sp=c.splines.new("POLY"); sp.points.add(len(coords)-1)
 for pt,co in zip(sp.points,coords):pt.co=(*co,1)
 o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); o.data.materials.append(mat)
for sg in (-1,1):
 edge=[]; segment=0
 for i,p in enumerate(P):
  t=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); q=p+Vector((t.z,0,-t.x)).normalized()*sg*12.9; q.y+=.3
  u=i/(n-1)
  if any(lo<=u<=hi for lo,hi in flight_ranges):
   if len(edge)>1: curve("Borde nieve %s tramo %02d"%(sg,segment),edge,.22,powder); segment+=1
   edge=[]
  else: edge.append(tuple(q))
 if len(edge)>1: curve("Borde nieve %s tramo %02d"%(sg,segment),edge,.22,powder)
# Tres rampas y señales de salto visibles
jumps=[]
for k,t in enumerate((.23,.53,.79),1):
 i=int(t*(n-1)); p=P[i]
 lo=max(0,int((t-.014)*(n-1))); hi=min(n-1,int((t+.014)*(n-1)))
 flight_distance=sum((P[k+1]-P[k]).length for k in range(lo,hi))
 jumps.append({"at":t,"gapStart":round(t-.014,4),"gapEnd":round(t+.014,4),"launch":True,"flightDistance":round(flight_distance,2),"arcHeight":4.0})
 bpy.ops.mesh.primitive_cube_add(size=1,location=(p.x,p.y+1.6,p.z)); o=bpy.context.object; o.name="Señal SALTO "+str(k); o.dimensions=(5.5,.22,1); o.data.materials.append(orange)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
# Pinos y rocas en laderas, fuera de la calzada
def tree(x,y,z,sc):
 bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.24*sc,radius2=.08*sc,depth=2*sc,location=(x,y+sc,z)); bpy.context.object.data.materials.append(wood)
 for k in range(3):
  bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=(1.05-k*.2)*sc,radius2=.03*sc,depth=1.5*sc,location=(x,y+(1+k*.58)*sc,z)); bpy.context.object.data.materials.append(pine)
random.seed(20261225)
for i in range(150):
 ix=random.randrange(n); p=P[ix]; t=(P[min(ix+1,n-1)]-P[max(ix-1,0)]).normalized(); side=Vector((t.z,0,-t.x)).normalized(); q=p+side*random.choice((-1,1))*random.uniform(17,40); tree(q.x,q.y-1,q.z,random.uniform(.7,1.4))
for i in range(45):
 ix=random.randrange(n); p=P[ix]; tangent=(P[min(ix+1,n-1)]-P[max(ix-1,0)]).normalized(); side=Vector((tangent.z,0,-tangent.x)).normalized()
 q=p+side*random.choice((-1,1))*random.uniform(25,44)+Vector((0,random.uniform(1,4),0))
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=q); o=bpy.context.object; o.name="Roca cordillerana"; o.scale=(random.uniform(1.4,3.0),random.uniform(1.8,3.6),random.uniform(1.4,3.0)); o.data.materials.append(rock)
# Túnel de hielo en el sector final
ix=int(n*.64); p=P[ix]; tangent=(P[ix+2]-P[ix-2]).normalized(); side=Vector((tangent.z,0,-tangent.x)).normalized()
for k in range(15):
 a=pi*k/14; q=p+side*(12.5*cos(a))+Vector((0,4.2*sin(a),0)); bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=1,location=q); o=bpy.context.object; o.name="Arco túnel hielo"; o.scale=(.65,.65,1.2); o.data.materials.append(ice)
# Laguna lateral
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=13,depth=.25,location=(38,-9,-170)); bpy.context.object.name="Laguna glaciar"; bpy.context.object.data.materials.append(ice)
# Iluminación y cámara de preview
w=bpy.context.scene.world or bpy.data.worlds.new("Cielo polar"); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.24,.39,.58,1); w.node_tree.nodes["Background"].inputs[1].default_value=.6
bpy.ops.object.light_add(type="AREA",location=(20,65,25)); l=bpy.context.object; l.data.energy=5200; l.data.shape="DISK"; l.data.size=55
bpy.ops.object.camera_add(location=(0,300,-110)); cam=bpy.context.object; cam.rotation_euler=(-pi/2,0,0); cam.data.type="ORTHO"; cam.data.ortho_scale=420
scn=bpy.context.scene; scn.camera=cam; scn.render.engine="CYCLES"; scn.cycles.samples=24; scn.render.resolution_x=720; scn.render.resolution_y=1080; scn.render.resolution_percentage=80; scn.render.image_settings.file_format="PNG"; scn.render.filepath="assets/models/preview/mundo_01_cordillera.png"; scn.view_settings.view_transform="Standard"; scn.view_settings.look="Medium High Contrast"; scn.render.image_settings.color_mode="RGBA"
bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action="DESELECT")
for o in scn.objects:
 if o.type not in {"CAMERA","LIGHT"}:o.select_set(True)
bpy.context.view_layer.objects.active=road
bpy.ops.export_scene.gltf(filepath="assets/models/raw/mundo_01_cordillera.glb",export_format="GLB",use_selection=True,export_apply=True)
route=[{"x":round(p.x,3),"y":round(p.y,3),"z":round(p.z,3)} for i,p in enumerate(P) if i%3==0 or i==n-1]
json.dump({"id":"mundo_01_cordillera","name":"Cordillera Austral","kind":"downhill","closed":False,"roadWidth":24.0,"centerline":route,"jumps":jumps,"flightGaps":[{"start":round(t-.014,4),"end":round(t+.014,4)} for t in (.23,.53,.79)],"features":["serpentine","banked_turns","three_jumps","ice_tunnel","pine_forest","glacier_lake"]},open("assets/tracks/mundo_01_cordillera.json","w"),ensure_ascii=False,indent=2)
print("MUNDO_01_OK",len(route),"puntos")
