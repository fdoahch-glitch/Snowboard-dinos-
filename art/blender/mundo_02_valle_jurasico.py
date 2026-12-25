import bpy, math, json, os, random
from mathutils import Vector
from math import sin, cos, pi
os.makedirs("assets/models/raw",exist_ok=True)
os.makedirs("assets/models/preview",exist_ok=True)
os.makedirs("assets/tracks",exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def mat(name,color,rough=.82,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metal
 return m
snow=mat("Nieve jurásica",(.78,.88,.91)); ice=mat("Hielo glaciar",(.12,.49,.62),.28); rock=mat("Roca volcánica",(.16,.22,.24)); basalt=mat("Basalto oscuro",(.075,.105,.12)); fernmat=mat("Helechos verdes",(.055,.28,.13)); fernlight=mat("Brotes verde claro",(.22,.48,.16)); cycadmat=mat("Cícadas",(.10,.24,.12)); bark=mat("Troncos",(.20,.105,.055)); pine=mat("Araucarias",(.045,.19,.12)); gold=mat("Señal de salto", (1,.34,.035),.45); bone=mat("Huesos fósiles",(.83,.77,.59)); skin=mat("Dinosaurio verde",(.22,.39,.18)); belly=mat("Vientre dinosaurio",(.48,.55,.28))
# Trazado abierto de descenso: cambios de dirección pronunciados y sin retorno al inicio.
control=[
 (-4,112,86),(-18,105,72),(-32,96,56),(-30,88,40),(-12,80,25),(18,71,10),(36,63,-7),(28,55,-24),(4,47,-40),(-25,39,-56),(-39,31,-73),(-24,23,-91),(8,15,-108),(38,7,-126),(30,-1,-144),(2,-9,-161),(-30,-17,-179),(-38,-25,-198),(-10,-33,-216),(24,-41,-235),(42,-49,-254),(18,-57,-273),(-18,-65,-292),(-36,-73,-312),(-8,-81,-333),(25,-89,-354),(18,-97,-376),(-12,-105,-397),(0,-113,-420)
]
def cat(a,b,c,d,t):
 return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
P=[]
for i in range(len(control)-1):
 for j in range(12):
  t=j/12
  P.append(Vector([cat(control[max(0,i-1)][k],control[i][k],control[i+1][k],control[min(len(control)-1,i+2)][k],t) for k in range(3)]))
P.append(Vector(control[-1]))
n=len(P)
gaps=[(.166,.188),(.386,.408),(.616,.638),(.836,.858)]
def bump(t,c,w,h):
 q=abs(t-c)/w
 return h*(.5+.5*cos(pi*q)) if q<1 else 0
for i,p in enumerate(P):
 t=i/(n-1)
 p.y+=2.8*sin(t*8*pi)+bump(t,.16,.035,5.2)+bump(t,.38,.035,6.0)+bump(t,.61,.035,5.5)+bump(t,.83,.035,6.5)
# Malla principal completa en Blender; se interrumpen cuatro zonas para saltos físicos.
verts=[]; faces=[]; across=14
for i,p in enumerate(P):
 tangent=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized()
 side=Vector((tangent.z,0,-tangent.x)).normalized()
 t=i/(n-1)
 bank=sin(t*17*pi)*.075
 for j in range(across+1):
  u=2*j/across-1
  q=p+side*(u*14)
  q.y+=bank*u*7 + .12*sin(t*21*pi)*u
  verts.append(tuple(q))
for i in range(n-1):
 mid=(i+.5)/(n-1)
 if any(a<=mid<=b for a,b in gaps): continue
 for j in range(across):
  a=i*(across+1)+j
  faces.append((a,a+across+1,a+across+2,a+1))
mesh=bpy.data.meshes.new("Malla descenso Valle Jurásico")
mesh.from_pydata(verts,[],faces); mesh.materials.append(snow); mesh.update()
road=bpy.data.objects.new("PISTA 00 — VALLE JURÁSICO — DESCENSO ABIERTO",mesh); bpy.context.collection.objects.link(road)
for f in mesh.polygons:f.use_smooth=True
solid=road.modifiers.new("Espesor de nieve","SOLIDIFY"); solid.thickness=.42
bev=road.modifiers.new("Bordes suavizados","BEVEL"); bev.width=.14; bev.segments=2
def tube(name,coords,radius,material):
 c=bpy.data.curves.new(name,"CURVE"); c.dimensions="3D"; c.bevel_depth=radius; c.bevel_resolution=2
 s=c.splines.new("POLY"); s.points.add(len(coords)-1)
 for pt,co in zip(s.points,coords):pt.co=(*co,1)
 o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); o.data.materials.append(material)
# Bordes laterales, con interrupciones alineadas a los cuatro huecos.
for sign in (-1,1):
 pts=[]; seg=0
 for i,p in enumerate(P):
  tan=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); side=Vector((tan.z,0,-tan.x)).normalized()
  q=p+side*sign*14.8+Vector((0,.28,0)); t=i/(n-1)
  if any(a<=t<=b for a,b in gaps):
   if len(pts)>1:tube("Borde de pista tramo "+str(seg),pts,.28,snow); seg+=1
   pts=[]
  else:pts.append(tuple(q))
 if len(pts)>1:tube("Borde de pista tramo final",pts,.28,snow)
# Indicadores de salto y plataformas de despegue/recepción.
jump_data=[]
for idx,(a,b) in enumerate(gaps,1):
 center=(a+b)/2; i=int(center*(n-1)); p=P[i]
 jump_data.append({"at":round(center,4),"gapStart":a,"gapEnd":b,"launch":True,"flightDistance":round(sum((P[k+1]-P[k]).length for k in range(max(0,int(a*(n-1))),min(n-1,int(b*(n-1))))),2),"arcHeight":5.0})
 for sideSign in (-1,1):
  q=p+Vector((sideSign*17,1,0))
  bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=1.3,radius2=.15,depth=3,location=q)
  bpy.context.object.name="Tótem señal SALTO "+str(idx); bpy.context.object.data.materials.append(gold)
# Vegetación prehistórica.
def tree(x,y,z,scale):
 bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=.24*scale,depth=3.0*scale,location=(x,y+1.5*scale,z)); bpy.context.object.data.materials.append(bark)
 for k in range(4):
  bpy.ops.mesh.primitive_cone_add(vertices=9,radius1=(1.45-k*.24)*scale,radius2=.04*scale,depth=2.3*scale,location=(x,y+(1.2+k*.48)*scale,z)); bpy.context.object.data.materials.append(pine)
def fern(x,y,z,scale):
 # tall central stem and radial fronds, all native Blender geometry
 bpy.ops.mesh.primitive_cylinder_add(vertices=7,radius=.09*scale,depth=1.8*scale,location=(x,y+.9*scale,z)); bpy.context.object.data.materials.append(fernmat)
 for k in range(7):
  ang=2*pi*k/7
  start=Vector((x,y+.55*scale,z)); end=Vector((x+cos(ang)*1.5*scale,y+1.15*scale,z+sin(ang)*1.5*scale))
  mid=(start+end)/2+Vector((0,.35*scale,0))
  tube("Fronda helecho", [tuple(start),tuple(mid),tuple(end)],.075*scale,fernlight)
  for j in range(1,5):
   u=j/5; c=start.lerp(end,u)
   for sideSign in (-1,1):
    tip=c+Vector((cos(ang+sideSign*.9)*.42*scale,-.12*scale,sin(ang+sideSign*.9)*.42*scale))
    tube("Foliolo", [tuple(c),tuple(tip)],.055*scale,fernmat)
def cycad(x,y,z,scale):
 bpy.ops.mesh.primitive_cylinder_add(vertices=9,radius=.38*scale,depth=1.2*scale,location=(x,y+.6*scale,z)); bpy.context.object.data.materials.append(bark)
 for k in range(9):
  a=2*pi*k/9; start=Vector((x,y+1.1*scale,z)); end=Vector((x+cos(a)*1.6*scale,y+.72*scale,z+sin(a)*1.6*scale))
  tube("Hoja de cícada",[tuple(start),tuple((start+end)/2+Vector((0,.22*scale,0)),),tuple(end)],.09*scale,cycadmat)
random.seed(20261226)
for i in range(155):
 ix=random.randrange(n); p=P[ix]; tan=(P[min(ix+1,n-1)]-P[max(ix-1,0)]).normalized(); side=Vector((tan.z,0,-tan.x)).normalized()
 q=p+side*random.choice((-1,1))*random.uniform(20,54); tree(q.x,q.y-2,q.z,random.uniform(.65,1.25))
for i in range(95):
 ix=random.randrange(n); p=P[ix]; tan=(P[min(ix+1,n-1)]-P[max(ix-1,0)]).normalized(); side=Vector((tan.z,0,-tan.x)).normalized()
 q=p+side*random.choice((-1,1))*random.uniform(17,32); fern(q.x,q.y-1,q.z,random.uniform(.65,1.2))
for i in range(48):
 ix=random.randrange(n); p=P[ix]; tan=(P[min(ix+1,n-1)]-P[max(ix-1,0)]).normalized(); side=Vector((tan.z,0,-tan.x)).normalized()
 q=p+side*random.choice((-1,1))*random.uniform(22,40); cycad(q.x,q.y-1,q.z,random.uniform(.7,1.15))
# Rocas, paredes de basalto y columnas volcánicas a los costados.
for i in range(78):
 ix=random.randrange(n); p=P[ix]; tan=(P[min(ix+1,n-1)]-P[max(ix-1,0)]).normalized(); side=Vector((tan.z,0,-tan.x)).normalized()
 q=p+side*random.choice((-1,1))*random.uniform(24,52)+Vector((0,random.uniform(0,3),0))
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=q); o=bpy.context.object; o.name="Roca volcánica"; o.scale=(random.uniform(2,5),random.uniform(2,7),random.uniform(2,5)); o.data.materials.append(rock if i%3 else basalt)
# Volcán al fondo del valle, fuera de la trazada.
bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=58,radius2=5,depth=82,location=(92,-72,-382))
vol=bpy.context.object; vol.name="Volcán jurásico"; vol.data.materials.append(basalt)
bpy.ops.mesh.primitive_torus_add(major_radius=9,minor_radius=2,major_segments=32,minor_segments=8,location=(92,-31,-382))
bpy.context.object.name="Cráter volcánico"; bpy.context.object.data.materials.append(rock)
# Río glaciar lateral serpenteante.
river=[]
for i,p in enumerate(P[::8]):
 tan=(P[min(i*8+1,n-1)]-P[max(i*8-1,0)]).normalized(); side=Vector((tan.z,0,-tan.x)).normalized()
 q=p+side*38+Vector((0,-4,0)); river.append(tuple(q))
tube("Río turquesa del valle",river,2.1,ice)
# Dos braquiosaurios estilizados, modelados íntegramente con primitivas.
def ellipsoid(name,loc,scale,material):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=1,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material); return o
def brachiosaur(x,y,z,scale):
 ellipsoid("Braquiosaurio cuerpo",(x,y+3*scale,z),(5*scale,3*scale,2.4*scale),skin)
 ellipsoid("Braquiosaurio vientre",(x,y+1.7*scale,z),(3.7*scale,1.5*scale,2*scale),belly)
 # cuello alto inclinado y cabeza
 tube("Cuello braquiosaurio",[(x+2*scale,y+3*scale,z),(x+3*scale,y+6*scale,z),(x+3.5*scale,y+10*scale,z),(x+3.2*scale,y+13*scale,z)],.95*scale,skin)
 ellipsoid("Cabeza braquiosaurio",(x+3.2*scale,y+13.5*scale,z), (1.7*scale,1.15*scale,1.2*scale),skin)
 tube("Cola braquiosaurio",[(x-4*scale,y+3*scale,z),(x-7*scale,y+2.7*scale,z),(x-10*scale,y+1.8*scale,z)],.48*scale,skin)
 for dx in (-2.8,2.8):
  for dz in (-1.35,1.35):
   tube("Pata braquiosaurio",[(x+dx*scale,y+2.5*scale,z+dz*scale),(x+dx*scale,y+.25*scale,z+dz*scale)],.72*scale,skin)
brachiosaur(-68,-42,-168,1.25)
brachiosaur(74,-92,-328,.92)
# Fósiles decorativos en rocas laterales.
for x,y,z in [(-54,-22,-82),(55,-57,-255),(-58,-88,-354)]:
 tube("Arco fósil",[(x-3,y,z),(x-2,y+2,z+1),(x,y+3,z),(x+2,y+2,z-1),(x+3,y,z)],.32,bone)
# Cielo, iluminación y cámara de preview vertical.
world=bpy.context.scene.world or bpy.data.worlds.new("Cielo jurásico"); bpy.context.scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.22,.38,.43,1); world.node_tree.nodes["Background"].inputs[1].default_value=.65
bpy.ops.object.light_add(type="AREA",location=(30,160,70)); light=bpy.context.object; light.data.energy=6500; light.data.shape="DISK"; light.data.size=75
bpy.ops.object.camera_add(location=(5,430,-160)); cam=bpy.context.object; cam.rotation_euler=(-pi/2,0,0); cam.data.type="ORTHO"; cam.data.ortho_scale=570
scene=bpy.context.scene; scene.camera=cam; scene.render.engine="CYCLES"; scene.cycles.samples=16
scene.render.resolution_x=800; scene.render.resolution_y=1200; scene.render.resolution_percentage=75
scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGBA"; scene.render.filepath="assets/models/preview/mundo_02_valle_jurasico.png"
scene.view_settings.view_transform="Standard"; scene.view_settings.look="Medium High Contrast"
bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action="DESELECT")
for o in scene.objects:
 if o.type not in {"CAMERA","LIGHT"}:o.select_set(True)
bpy.context.view_layer.objects.active=road
bpy.ops.export_scene.gltf(filepath="assets/models/raw/mundo_02_valle_jurasico.glb",export_format="GLB",use_selection=True,export_apply=True)
route=[{"x":round(p.x,3),"y":round(p.y,3),"z":round(p.z,3)} for i,p in enumerate(P) if i%3==0 or i==n-1]
json.dump({"id":"mundo_02_valle_jurasico","name":"Valle Jurásico","kind":"downhill","closed":False,"roadWidth":28.0,"centerline":route,"jumps":jump_data,"flightGaps":[{"start":a,"end":b} for a,b in gaps],"features":["open_downhill","serpentine_switchbacks","banked_turns","four_jumps","prehistoric_ferns","cycads","brachiosaurus","volcanic_valley","glacial_river","fossils"]},open("assets/tracks/mundo_02_valle_jurasico.json","w"),ensure_ascii=False,indent=2)
print("MUNDO_02_VALLE_JURASICO_OK",len(route),"puntos; 4 saltos; pista abierta")
