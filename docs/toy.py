"""Іграшкові 3D-сцени гри для екранів iPhone на сторінці завантаження. pip install bpy shapely pillow numpy; python3 toy.py burst|island ширина семпли вихід.webp"""
import bpy,math,random,sys,os,time
import numpy as np
from mathutils import Vector
from shapely.geometry import LineString,Polygon,box,Point
from shapely.ops import unary_union
from PIL import Image,ImageFilter,ImageDraw
R=random.Random(5)
def lin(h):
    return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(1,3,5)))+(1,)
def reset(amb,strength):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.world=bpy.data.worlds.new('w');s.world.use_nodes=True
    b=s.world.node_tree.nodes['Background'];b.inputs[0].default_value=lin(amb);b.inputs[1].default_value=strength;return s
M={}
def mat(c,rough=.22,metal=0,emit=0,coat=1):
    k=(c,rough,metal,emit,coat)
    if k in M:return M[k]
    m=bpy.data.materials.new(str(k));m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'].inputs
    p['Base Color'].default_value=lin(c);p['Roughness'].default_value=rough;p['Metallic'].default_value=metal;p['Coat Weight'].default_value=coat;p['Coat Roughness'].default_value=.06
    if emit:p['Emission Color'].default_value=lin(c);p['Emission Strength'].default_value=emit
    M[k]=m;return m
def put(o,m,par=None,loc=(0,0,0),rot=(0,0,0)):
    if o.name not in bpy.context.collection.objects:bpy.context.collection.objects.link(o)
    o.location=loc;o.rotation_euler=rot;o.parent=par;o.data.materials.append(m);return o
def empty(loc=(0,0,0),rot=(0,0,0),s=1,par=None):
    o=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.scale=(s,s,s);o.parent=par;return o
def rbox(size,m,par=None,loc=(0,0,0),r=.08,rot=(0,0,0)):
    x,y,z=(a/2 for a in size);v=[(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    me=bpy.data.meshes.new('b');me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);o=put(bpy.data.objects.new('b',me),m,par,loc,rot)
    b=o.modifiers.new('b','BEVEL');b.width=r;b.segments=5
    for p in me.polygons:p.use_smooth=True
    w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;return o
def flat(shape,depth,bev,m,par=None,loc=(0,0,0),rot=(0,0,0)):
    """Плоска фігура shapely як об'ємна деталь із круглою фаскою, обличчям до +Z."""
    c=bpy.data.curves.new('c','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=depth/2;c.bevel_depth=bev;c.bevel_resolution=3
    for g in getattr(shape,'geoms',[shape]):
        for ring in[g.exterior,*g.interiors]:
            pts=list(ring.coords)[:-1];s=c.splines.new('POLY');s.points.add(len(pts)-1);s.use_cyclic_u=True
            for q,(x,y) in zip(s.points,pts):q.co=(x,y,0,1)
    return put(bpy.data.objects.new('c',c),m,par,loc,rot)
arc=lambda cx,cy,r,a,b,n=14:[(cx+r*math.cos(math.radians(a+(b-a)*i/n)),cy+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def sign(k):
    L=lambda p,w,cap=2:LineString(p).buffer(w/2,cap_style=cap,join_style=2 if cap==2 else 1)
    if k=='c':g=unary_union([L([(18.8,7.2),(15,3.5),(8.5,3.5),(4,8),(4,16),(8.5,20.5),(15,20.5),(18.8,16.8)],2.8),box(10,9.2,15.6,14.8)])
    if k=='b':g=unary_union([L([(7.5,3.5),(13,3.5)]+arc(13,7.75,4.25,-90,90)+[(12,12)],2.8,1),L([(13,12)]+arc(13,16.25,4.25,-90,90)+[(7.5,20.5)],2.8,1),L([(3,9.8),(11,9.8)],2.6,1),L([(3,14.2),(11,14.2)],2.6,1)])
    if k=='o':g=unary_union([L([(5,4.8),(13.8,4.8)]+arc(13.8,8.35,3.55,-90,90)+[(8.6,11.9)],2.9),L([(8.6,11.9),(14.6,11.9)]+arc(14.6,15.55,3.65,-90,90)+[(5,19.2)],2.9),L([(8.6,4.8),(8.6,19.2)],2.9),*[L([(x,a),(x,b)],2.4) for x in(10.4,14.2) for a,b in((1.4,4.8),(19.2,22.6))]])
    from shapely.affinity import affine_transform
    return affine_transform(g,[1/12,0,0,-1/12,-1,1]).simplify(.004)
C=dict(c=('#12c878','#07834c','#7dffc0'),b=('#2f6bff','#1238b8','#a9ccff'),o=('#ffae00','#d97a00','#ffe88a'),p=('#ff2f7d','#b00a52','#ffb3d2'))
def coin(k,loc,r=.5,rot=(0,0,0),par=None):
    e=empty(loc,rot,r,par);hi,lo,li=C[k];disc=Point(0,0).buffer(.93,32)
    flat(disc,.16,.07,mat(hi,.18,emit=.14),e);flat(disc.difference(Point(0,0).buffer(.8,32)),.24,.04,mat(li,.16),e)
    flat(sign(k).buffer(0) if k!='p' else disc.buffer(-.5),.36,.025,mat('#ffffff',.2,emit=.35),e).scale=(.62,.62,1);return e
def petal(r):
    def bz(a,b,c,d,n=9):return[tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*d[i] for i in(0,1)) for t in(j/n for j in range(n+1))]
    return Polygon(bz((0,-.1*r),(.55*r,-.8*r),(.95*r,-.4*r),(.88*r,.1*r))+bz((.88*r,.1*r),(.5*r,-.1*r),(.2*r,.2*r),(0,.1*r))[1:]).buffer(0)
def gpu(loc,rot,s,body,par=None,blade=None):
    """Відеокарта обличчям до +Z: 5.4 × 2.3."""
    e=empty(loc,rot,s,par);hi,lo,li=C[body]
    rbox((5.4,2.3,.62),mat(hi,.16),e,r=.2);rbox((5.2,.44,.3),mat(lo,.25),e,(0,-.88,.23),.1)
    rbox((4.8,.12,.12),mat('#ffffff',.2,emit=5),e,(0,1.0,.32),.05)
    for i in range(16):rbox((.12,.4,.1),mat('#1a0b33',.4),e,(-2.3+i*.307,-.88,.38),.03)
    rbox((.16,2.9,.9),mat('#e9ecff',.18,.7),e,(-2.82,-.1,-.05),.05)
    rbox((2.5,.4,.12),mat('#0b6b4a',.4),e,(-1,-1.25,-.1),.03)
    for i in range(10):rbox((.16,.34,.17),mat('#ffc21a',.15,.8),e,(-2.12+i*.25,-1.3,-.1),.03)
    for x in(-1.72,0,1.72):
        w=Point(0,0).buffer(.8,28);flat(w,.06,.02,mat('#160a36',.3),e,(x,.13,.31))
        flat(w.difference(Point(0,0).buffer(.7,28)),.14,.04,mat(li,.15,emit=.9),e,(x,.13,.36))
        f=empty((x,.13,.4),(0,0,R.random()*6),1,e)
        for i in range(7):flat(petal(.68),.03,.012,mat(blade or li,.2,emit=.3),f,rot=(.22,0,i*math.tau/7))
        flat(Point(0,0).buffer(.2,20),.12,.05,mat(hi,.15),e,(x,.13,.46));flat(Point(0,0).buffer(.08,16),.1,.02,mat('#ffffff',.2,emit=6),e,(x,.13,.54))
    return e
def area(loc,at,size,power,c):
    l=bpy.data.lights.new('l','AREA');l.size=size;l.energy=power;l.color=lin(c)[:3];o=bpy.data.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def cam(loc,at,lens,focus=None,f=2.8):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o;o.location=loc;o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if focus:c.dof.use_dof=True;c.dof.focus_distance=focus;c.dof.aperture_fstop=f
def confetti(n,box3,sc=1):
    for i in range(n):
        k=R.choice('cbop');p=[R.uniform(a,b) for a,b in box3]
        if abs(p[0])<1.6 and abs(p[2])<1.2:continue
        rbox((.2*sc,.12*sc,.03),mat(C[k][R.choice([0,2])],.2,emit=.5),None,p,.012,[R.uniform(0,6) for _ in range(3)])
def bg(w,h,top,mid,low,cy,rays):
    y,x=np.mgrid[0:h,0:w].astype(float);x=(x-w/2)/w;y=y/h;c=[np.array([int(q[i:i+2],16) for i in(1,3,5)],float) for q in(top,mid,low)]
    t=np.clip(y,0,1)[...,None];a=np.where(t<.5,c[0]+(c[1]-c[0])*t*2,c[1]+(c[2]-c[1])*(t-.5)*2)
    dy=(y-cy)*h/w;r=np.hypot(x,dy);ang=np.arctan2(dy,x);ray=np.clip((np.sin(ang*13)*1.0+.15)*4,0,1)*np.exp(-r*.9)*rays
    glow=np.exp(-(r/.55)**2);a=a+(255-a)*(ray*.3+glow*.55)[...,None];return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def render(w,sm,out,back):
    s=bpy.context.scene;h=round(w*650/300);s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=sm;s.cycles.use_denoising=True;s.cycles.max_bounces=6;s.cycles.device='CPU';s.render.film_transparent=True
    s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.filepath=os.path.abspath(out)+'.png';t=time.time();bpy.ops.render.render(write_still=True);print('render',round(time.time()-t),'s')
    f=Image.open(out+'.png').convert('RGBA');b=bg(w,h,*back).convert('RGBA');b.alpha_composite(f);im=np.asarray(b.convert('RGB')).astype(float)
    fa=np.asarray(f).astype(float);hot=fa[...,:3]*(fa[...,3:]/255)*np.clip((fa[...,:3].max(2,keepdims=True)-205)/50,0,1)
    for rad,k in((w*.012,.35),(w*.05,.3)):
        g=np.asarray(Image.fromarray(hot.astype('uint8')).filter(ImageFilter.GaussianBlur(rad))).astype(float)*k;im=255-(255-im)*(255-g)/255
    Image.fromarray(np.clip(im,0,255).astype('uint8')).save(out,quality=88,method=6)
def burst(w,sm,out):
    reset('#ffffff',.42);area((-5,-7,8),(0,0,0),5,560,'#ffffff');area((7,-3,2),(0,0,0),4,260,'#ff8fd0');area((-6,-1,-5),(0,0,0),5,240,'#8fc0ff');area((0,5,6),(0,0,1),5,700,'#ffe0a0')
    gpu((0,0,-1.0),(math.radians(72),math.radians(-13),math.radians(-16)),.78,'p')
    # фонтан монет: дрібні біля карти, великі ближче до глядача
    for i in range(46):
        t=i/45;a=R.uniform(-1,1);z=.5+t*6.4;x=a*(.8+z*.42);coin(R.choice('ccboo'),(x,R.uniform(.2,2.4)-t*1.5,z),R.uniform(.24,.42)+t*.2,(math.radians(90)+R.uniform(-.8,.8),R.uniform(-.8,.8),R.uniform(-.7,.7)))
    for k,p,r,rot in(('o',(-1.0,-2.3,2.3),.74,(1.35,.25,.35)),('c',(1.15,-2.1,1.35),.62,(1.7,-.3,-.35)),('b',(1.0,-1.9,3.7),.58,(1.3,-.2,-.5)),('c',(-1.25,-1.6,4.25),.55,(1.75,.3,.4)),('o',(-1.25,-2.6,-3.1),.7,(1.2,.4,.5)),('b',(1.35,-2.4,-3.5),.62,(1.8,-.35,-.3)),('c',(.1,-1.2,-4.0),.55,(1.3,.1,.2))):coin(k,p,r,rot)
    confetti(150,((-3.6,3.6),(-2,3),(-6,7)))
    cam((0,-17,.4),(0,0,.45),52,17,1.2);render(w,sm,out,('#5a1fe0','#c02be8','#ff4f9a',.60,1))
def island(w,sm,out):
    reset('#ffffff',.42);area((-7,-8,12),(0,0,0),6,1050,'#fff4e0');area((8,-4,5),(0,0,1),5,380,'#ffb0dd');area((-4,8,6),(0,0,1),6,500,'#a9dcff');area((0,-4,-8),(0,0,-1),6,420,'#9a7bff')
    rbox((6.2,6.2,.7),mat('#7b3bff',.18),None,(0,0,-.35),.3);rbox((6.5,6.5,.28),mat('#ffffff',.2),None,(0,0,.02),.13);rbox((5.7,5.7,.2),mat('#3a1ca8',.25),None,(0,0,.12),.09)
    for i,(z,) in enumerate(((-1.0,),(-1.55,),(-2.0,))):rbox((5-i*1.4,5-i*1.4,.6),mat(('#5a23d6','#4316b0','#32108a')[i],.25),None,(0,0,z),.26)
    # сходи-графік чотирма кольорами логотипа, на кожній сходинці карта або монета
    for i,k in enumerate('cbop'):
        h=1.0+i*1.15;x=-2.1+i*1.4;rbox((1.22,1.5,h),mat(C[k][0],.14),None,(x,1.75,.2+h/2),.16);rbox((.92,.06,.1),mat('#ffffff',.2,emit=4),None,(x,.99,h-.05),.03)
        coin('cboo'[i],(x,1.65,h+.78),.5,(math.radians(90),0,math.radians(-38)))
    for i,(k,y) in enumerate((('c',-.15),('b',-1.25),('o',-2.3))):
        rbox((4.0,.62,.2),mat('#ffffff',.2),None,(-.75,y,.3),.08);gpu((-.75,y,1.22),(math.radians(80),0,0),.66,k)
    for x,y,n,k in((2.2,-.4,7,'o'),(2.35,-1.5,4,'c'),(1.95,-2.45,2,'b')):
        for j in range(n):coin(k,(x+R.uniform(-.04,.04),y+R.uniform(-.04,.04),.33+j*.17),.52,(0,0,R.random()*6))
    for i in range(34):
        a=R.uniform(0,math.tau);r=R.uniform(3.2,5);coin(R.choice('cbo'),(r*math.cos(a),r*math.sin(a),R.uniform(-6.5,9)),R.uniform(.26,.5),[R.uniform(.6,2.2),R.uniform(-.8,.8),R.uniform(-1,1)])
    for k,p,r,rot in(('o',(1.2,-6.2,-2.7),1.0,(1.25,.3,.75)),('c',(3.6,-3.2,-3.4),.85,(1.7,-.2,.5)),('b',(4.9,-1.6,-1.9),.62,(1.2,.3,.9)),('o',(-3.2,2.2,6.0),.8,(1.5,.2,.5))):coin(k,p,r,rot)
    confetti(120,((-5,5),(-5,5),(-5,9)),1.4)
    d=26;az=math.radians(38);el=math.radians(27);cam((d*math.sin(az)*math.cos(el),-d*math.cos(az)*math.cos(el),d*math.sin(el)+1),(-.1,0,1.0),50);render(w,sm,out,('#0b6bff','#18c3f5','#5cf0c0',.45,1))
if __name__=='__main__':dict(burst=burst,island=island)[sys.argv[1]](int(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]))
