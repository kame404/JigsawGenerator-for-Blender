bl_info={"name":"JigsawGenerator","author":"kame404","version":(0, 1, 0),"blender":(2,80,0),"location":"View3D > Sidebar > JigsawGenerator","description":"Generates jigsaw puzzles with a GUI panel and live preview. Based on Draradech's algorithm. https://github.com/Draradech/jigsaw","warning":"","doc_url":"","category":"Add Mesh"}
import bpy,math
from mathutils import Vector
import bmesh
class JigsawGenerator:
    def __init__(self,width,height,xn,yn,seed,tab_size_percent,jitter_percent,corner_radius,resolution=16):
        self.width,self.height,self.xn,self.yn=width,height,xn,yn
        self.seed_start=seed
        self.radius=min(corner_radius,width/(2*xn),height/(2*yn))
        self.resolution=resolution
        self.t=tab_size_percent/200.0
        self.j=jitter_percent/100.0
        self.offset_x,self.offset_y=-self.width/2,-self.height/2
        self.seed=self.a=self.b=self.c=self.d=self.e=self.xi=self.yi=self.vertical=0
        self.flip=False
    def random(self):
        x=math.sin(self.seed)*10000;self.seed+=1;return x-math.floor(x)
    def uniform(self,min_val,max_val):return min_val+self.random()*(max_val-min_val)
    def rbool(self):return self.random()>0.5
    def first(self):self.e=self.uniform(-self.j,self.j);self.next()
    def next(self):
        self.flip,flipold=self.rbool(),self.flip;self.a=self.e if self.flip==flipold else -self.e;self.b,self.c=self.uniform(-self.j,self.j),self.uniform(-self.j,self.j);self.d,self.e=self.uniform(-self.j,self.j),self.uniform(-self.j,self.j)
    def sl(self):return self.height/self.yn if self.vertical else self.width/self.xn
    def sw(self):return self.width/self.xn if self.vertical else self.height/self.yn
    def ol(self):return(self.height/self.yn)*self.yi if self.vertical else(self.width/self.xn)*self.xi
    def ow(self):return(self.width/self.xn)*self.xi if self.vertical else(self.height/self.yn)*self.yi
    def l(self,v):return self.ol()+self.sl()*v
    def w(self,v):return self.ow()+self.sw()*v*(-1.0 if self.flip else 1.0)
    def _sample_bezier(self,p0,p1,p2,p3):
        points=[];i=1
        while i<=self.resolution:t=i/self.resolution;omt=1-t;points.append(p0*(omt**3)+p1*(3*omt**2*t)+p2*(3*omt*t**2)+p3*(t**3));i+=1
        return points
    def _generate_jigsaw_edge(self):
        coord=(lambda l,w:Vector((w,l,0)))if self.vertical else(lambda l,w:Vector((l,w,0)))
        p_start=coord(self.l(0.0),self.w(0.0));p1=coord(self.l(0.2),self.w(self.a));p2=coord(self.l(0.5+self.b+self.d),self.w(-self.t+self.c));p3=coord(self.l(0.5-self.t+self.b),self.w(self.t+self.c));p4=coord(self.l(0.5-2*self.t+self.b-self.d),self.w(3*self.t+self.c));p5=coord(self.l(0.5+2*self.t+self.b-self.d),self.w(3*self.t+self.c));p6=coord(self.l(0.5+self.t+self.b),self.w(self.t+self.c));p7=coord(self.l(0.5+self.b+self.d),self.w(-self.t+self.c));p8=coord(self.l(0.8),self.w(self.e));p9=coord(self.l(1.0),self.w(0.0))
        return[pt+Vector((self.offset_x,self.offset_y,0))for pt in([p_start]+self._sample_bezier(p_start,p1,p2,p3)+self._sample_bezier(p3,p4,p5,p6)+self._sample_bezier(p6,p7,p8,p9))]
    def _generate_straight_edge(self,start_pos,end_pos):
        res=self.resolution*3;return[start_pos.lerp(end_pos,i/res)for i in range(res+1)]
    def _generate_corner_edge(self,center,radius,start_angle,end_angle):
        res=max(4,int(self.resolution/2));return[Vector((center.x+radius*math.cos(a:=start_angle+(end_angle-start_angle)*(i/res)),center.y+radius*math.sin(a),0))for i in range(res+1)]
    def generate_all_pieces(self):
        self.seed=self.seed_start;h_edges=[[None for _ in range(self.xn)]for _ in range(self.yn-1)];v_edges=[[None for _ in range(self.xn-1)]for _ in range(self.yn)]
        self.vertical=0
        for yi in range(self.yn-1):
            self.yi=yi+1;self.first()
            for xi in range(self.xn):self.xi=xi;h_edges[yi][xi]=self._generate_jigsaw_edge();self.next()
        self.vertical=1
        for xi in range(self.xn-1):
            self.xi=xi+1;self.first()
            for yi in range(self.yn):self.yi=yi;v_edges[yi][xi]=self._generate_jigsaw_edge();self.next()
        all_outlines=[]
        for yi in range(self.yn):
            for xi in range(self.xn):
                px,py=self.width/self.xn,self.height/self.yn
                bottom=h_edges[yi-1][xi] if yi>0 else (lambda s,e:self._generate_corner_edge(s+Vector((self.radius,self.radius,0)),self.radius,math.pi,1.5*math.pi)+self._generate_straight_edge(s+Vector((self.radius,0,0)),e)[1:] if xi==0 else self._generate_straight_edge(s,e-Vector((self.radius,0,0)))+self._generate_corner_edge(e+Vector((-self.radius,self.radius,0)),self.radius,1.5*math.pi,2*math.pi)[1:] if xi==self.xn-1 else self._generate_straight_edge(s,e))(Vector((self.offset_x+xi*px,self.offset_y,0)),Vector((self.offset_x+(xi+1)*px,self.offset_y,0)))
                right=v_edges[yi][xi] if xi<self.xn-1 else (lambda s,e:self._generate_straight_edge(s+Vector((0,self.radius,0)),e) if yi==0 else self._generate_straight_edge(s,e-Vector((0,self.radius,0)))+self._generate_corner_edge(e+Vector((-self.radius,-self.radius,0)),self.radius,0,0.5*math.pi)[1:] if yi==self.yn-1 else self._generate_straight_edge(s,e))(Vector((self.offset_x+self.width,self.offset_y+yi*py,0)),Vector((self.offset_x+self.width,self.offset_y+(yi+1)*py,0)))
                top=h_edges[yi][xi][::-1] if yi<self.yn-1 else (lambda s,e:self._generate_straight_edge(s-Vector((self.radius,0,0)),e) if xi==self.xn-1 else self._generate_straight_edge(s,e+Vector((self.radius,0,0)))+self._generate_corner_edge(e+Vector((self.radius,-self.radius,0)),self.radius,0.5*math.pi,math.pi)[1:] if xi==0 else self._generate_straight_edge(s,e))(Vector((self.offset_x+(xi+1)*px,self.offset_y+self.height,0)),Vector((self.offset_x+xi*px,self.offset_y+self.height,0)))
                left=v_edges[yi][xi-1][::-1] if xi>0 else (lambda s,e:self._generate_straight_edge(s-Vector((0,self.radius,0)),e) if yi==self.yn-1 else self._generate_straight_edge(s,e+Vector((0,self.radius,0))) if yi==0 else self._generate_straight_edge(s,e))(Vector((self.offset_x,self.offset_y+(yi+1)*py,0)),Vector((self.offset_x,self.offset_y+yi*py,0)))
                all_outlines.append(bottom[:-1]+right[:-1]+top[:-1]+left[:-1])
        return all_outlines
def create_and_separate_jigsaw(params,collection_name="JigsawPuzzle",gap=0.0):
    if collection_name in bpy.data.collections:
        collection=bpy.data.collections[collection_name]
        for obj in collection.objects:bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.collections.remove(collection)
    if collection_name in bpy.data.objects:bpy.data.objects.remove(bpy.data.objects[collection_name],do_unlink=True)
    puzzle_col=bpy.data.collections.new(collection_name);bpy.context.scene.collection.children.link(puzzle_col);parent_empty=bpy.data.objects.new(collection_name,None);puzzle_col.objects.link(parent_empty)
    gen=JigsawGenerator(**params);all_piece_outlines=gen.generate_all_pieces()
    for i,piece_verts in enumerate(all_piece_outlines):
        name=f"Piece_{i:04d}";mesh=bpy.data.meshes.new(name=f"{name}_Mesh");mesh.from_pydata(piece_verts,[],[tuple(range(len(piece_verts)))]);mesh.update();uv_layer=mesh.uv_layers.new(name="UVMap")
        for vert_idx,vert in enumerate(mesh.vertices):uv_layer.data[vert_idx].uv=((vert.co.x-gen.offset_x)/gen.width,(vert.co.y-gen.offset_y)/gen.height)
        if gap>1e-5:
            bm=bmesh.new();bm.from_mesh(mesh);inset_geom=bmesh.ops.inset_region(bm,faces=list(bm.faces),thickness=gap,use_boundary=True,depth=0);bmesh.ops.delete(bm,geom=inset_geom.get('faces',[]),context='FACES');bm.to_mesh(mesh);bm.free()
        obj=bpy.data.objects.new(name=name,object_data=mesh);obj.parent=parent_empty;puzzle_col.objects.link(obj)
    print(f"Created '{collection_name}' with {len(all_piece_outlines)} pieces.")
def delayed_update():bpy.ops.object.generate_jigsaw('EXEC_DEFAULT');return None
def trigger_update(self,context):
    if context.scene.jigsaw_props.auto_update:bpy.app.timers.is_registered(delayed_update)and bpy.app.timers.unregister(delayed_update);bpy.app.timers.register(delayed_update,first_interval=0.01)
class JigsawProperties(bpy.types.PropertyGroup):
    collection_name:bpy.props.StringProperty(name="Collection Name",default="JigsawPuzzle",update=trigger_update)
    width:bpy.props.FloatProperty(name="Width",default=12.0,min=0.1,soft_max=20.0,unit='LENGTH',update=trigger_update)
    height:bpy.props.FloatProperty(name="Height",default=8.0,min=0.1,soft_max=20.0,unit='LENGTH',update=trigger_update)
    xn:bpy.props.IntProperty(name="Pieces (X)",default=6,min=1,soft_max=50,update=trigger_update)
    yn:bpy.props.IntProperty(name="Pieces (Y)",default=4,min=1,soft_max=50,update=trigger_update)
    seed:bpy.props.IntProperty(name="Seed",default=404,update=trigger_update)
    tab_size_percent:bpy.props.FloatProperty(name="Tab Size",default=20.0,min=0.0,max=100.0,subtype='PERCENTAGE',update=trigger_update)
    jitter_percent:bpy.props.FloatProperty(name="Jitter",default=5.0,min=0.0,max=100.0,subtype='PERCENTAGE',update=trigger_update)
    corner_radius:bpy.props.FloatProperty(name="Corner Radius",default=0.1,min=0.0,soft_max=1.0,unit='LENGTH',update=trigger_update)
    resolution:bpy.props.IntProperty(name="Resolution",default=12,min=2,soft_max=64,update=trigger_update)
    gap:bpy.props.FloatProperty(name="Gap",default=0.01,min=0.0,soft_max=0.1,unit='LENGTH',precision=4,update=trigger_update)
    auto_update:bpy.props.BoolProperty(name="Auto Update",default=True)
class OBJECT_OT_GenerateJigsaw(bpy.types.Operator):
    bl_idname="object.generate_jigsaw";bl_label="Generate Jigsaw";bl_description="Generates jigsaw puzzle pieces based on the settings";bl_options={'REGISTER','UNDO'}
    def execute(self,context):
        props=context.scene.jigsaw_props;params={name:getattr(props,name)for name in["width","height","xn","yn","seed","tab_size_percent","jitter_percent","corner_radius","resolution"]};create_and_separate_jigsaw(params,collection_name=props.collection_name,gap=props.gap);self.report({'INFO'},f"Jigsaw puzzle '{props.collection_name}' generated.");return{'FINISHED'}
class VIEW3D_PT_JigsawPanel(bpy.types.Panel):
    bl_label="Jigsaw Generator";bl_idname="VIEW3D_PT_JIGSAW_GENERATOR";bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Jigsaw'
    def draw(self,context):
        layout=self.layout;props=context.scene.jigsaw_props
        for label,icon,items in[("General Settings",'SETTINGS',[("collection_name",),("width",),("height",),("xn","yn")]),("Shape",'SHAPEKEY_DATA',[("seed",),("tab_size_percent",),("jitter_percent",)]),("Quality & Style",'MOD_SUBSURF',[("corner_radius",),("resolution",),("gap",)])]:
            box=layout.box();box.label(text=label,icon=icon)
            for item_row in items:
                row=box.row(align=True)
                for prop_name in item_row:row.prop(props,prop_name)
        layout.separator();row=layout.row(align=True);row.prop(props,"auto_update");row_op=row.row();row_op.enabled=not props.auto_update;row_op.operator("object.generate_jigsaw",text="Generate",icon='FILE_REFRESH')
classes=(JigsawProperties,OBJECT_OT_GenerateJigsaw,VIEW3D_PT_JigsawPanel)
def register():
    for cls in classes:bpy.utils.register_class(cls)
    bpy.types.Scene.jigsaw_props=bpy.props.PointerProperty(type=JigsawProperties)
def unregister():
    del bpy.types.Scene.jigsaw_props
    for cls in reversed(classes):bpy.utils.unregister_class(cls)
if __name__=="__main__":
    try:unregister()
    except Exception:pass
    register()