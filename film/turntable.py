from pathlib import Path
import math,sys,os,subprocess,json,time,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
import moderngl as gl
from scipy.ndimage import gaussian_filter
from scipy.interpolate import PchipInterpolator
import imageio_ffmpeg
DIR=Path(__file__).resolve().parent
ROOT=DIR.parent
PUB=ROOT/'public'
OUT=DIR/'renders'
OUT.mkdir(exist_ok=True)
data=json.loads((PUB/'data.json').read_text(encoding='utf-8-sig'))['builds']
W,H=1920,1440
FPS=30
DUR=24
N=FPS*DUR
S=2
def tofont(name,w=700):
    target=DIR/(name+str(w)+'.ttf')
    if not target.exists():
        p=PUB/'fonts'/f'{name}-{w}.woff2'
        ft=TTFont(p)
        ft.flavor=None;ft.save(target)
    return str(target)
def fnt(name,w,size):
    return ImageFont.truetype(tofont(name,w),round(size*S))
def overlay():
    # Draw the typographic layer at print resolution, once.
    im=Image.new('RGBA',(W*S,H*S))
    dr=ImageDraw.Draw(im)
    black='#15171b'
    soft='#4b5159'
    green='#00674c'
    def text(x,y,strng,font,fill=black,track=0,just='center'):
        units=[font.getlength(c) for c in strng]
        width=sum(units)+(len(units)-1)*track*S
        if just=='center':x-=width/(2*S)
        if just=='right':x-=width/S
        for u,c in zip(units,strng):
            dr.text((int(x*S),round(y*S)),c,font=font,fill=fill,anchor='ls')
            x+=u/S+track
    def rounded(box,r,fill):
        dr.rounded_rectangle([round(q*S) for q in box],r*S,fill=fill)
    def check(x,y,d,color):
        for row in range(3):
            for col in range(5):
                if (row+col)%2==0:
                    xx=(x+col*d-1.8*row)*S; yy=(y+row*d)*S
                    dr.polygon([(xx,yy),(xx+d*S,yy),(xx+(d-1.8)*S,yy+d*S),(xx-1.8*S,yy+d*S)],fill=color)
    winner=min(data,key=lambda r:r['output_tokens'])['id']
    blue='#124ea6'
    for i,r in enumerate(data):
        x=320+640*(i%3)
        y=720*(i//3)
        win=r['id']==winner
        text(x,y+91,r['name'],fnt('space-grotesk',700,67),track=-2.6)
        if win:
            rounded((x-148,y+518,x+148,y+554),18,'#ffeb9e')
            text(x,y+544,'Fewest output tokens',fnt('inter',700,22),'#584618',track=-.5)
        text(x,y+608,f"{r['output_tokens']:,} tokens",fnt('inter',700,55),blue if win else black,track=-2.)
        text(x,y+663,f"{r['lines']} lines  ·  {r['creative_ms']:.2f} ms / car",fnt('inter',500,31),fill=soft,track=-.8)
    return np.asarray(im.resize((W,H),Image.Resampling.LANCZOS))
def VERT():
    return """#version 330
    in vec3 pos;
    in vec3 rgb;
    in vec3 normal;
    in float ao;
    in float panel;
    out vec3 color;
    out float depthDist;
    uniform mat3 camera;
    uniform float scale;
    uniform float lens;
    uniform float cy;
    void main(){
        vec3 P=pos-vec3(56.,14.65,26.);
        vec3 ca=camera*P;
        float w=1.-ca.z/lens;
        vec2 center=vec2((mod(panel,3.)-1.)*(2./3.),1.-floor(panel/3.)-cy/720.);
        vec2 plane=ca.xy*scale/vec2(960.,720.);
        gl_Position=vec4(center*w+plane,-ca.z/128.,w);
        vec3 n=camera*normal;
        vec3 V=normalize(vec3(0.,0.,lens)-ca);
        vec3 col=rgb/255.;
        float y=pos.y;
        float up=max(normal.y,0.);
        float down=max(-normal.y,0.);
        vec3 key=normalize(vec3(-.50,.86,.48));
        float keyLight=max(dot(n,key),0.);
        float sky=.865+.087*up-.25*down+.136*keyLight+.024*n.z;
        sky*=1.-.16*exp(-.23*y);
        float occl=1.-.075*ao;
        vec3 radiance=col*sky;
        vec3 R=reflect(-V,n);
        // Two long studio softboxes. The car revolves under a fixed light rig.
        float paint=smoothstep(.15,.53,col.b-col.r);
        float glass=smoothstep(.04,.18,col.b-col.r);
        float metal=smoothstep(.18,.8,col.b)*(1.-glass);
        float polish=max(max(.60*paint,glass),metal*.57);
        float strip1=smoothstep(.935,.999,dot(R,normalize(vec3(-.78,.48,.38))));
        float strip2=smoothstep(.885,.998,dot(R,normalize(vec3(.72,.65,-.24))));
        float edge=pow(1.-max(0.,dot(n,V)),3.);
        float sweep=pow(max(0.,cos(ca.x*.048+ca.y*.031+R.x*3.3)),12.);
        float spec=polish*((.058+.062*sweep)*strip1+.056*strip2+.043*edge+.043*sweep*keyLight);
        radiance+=spec*vec3(.93,.975,1.);
        color=clamp(radiance*occl,0.,1.);
        depthDist=ca.z;
    }"""
FRAG="""#version 330
in vec3 color;
out vec4 outColor;
void main(){ outColor=vec4(color,1.0); }
"""
SCREEN="""#version 330
out vec2 uv;
void main(){
    vec2 xy=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
    gl_Position=vec4(xy*2.-1.,0.,1.);
    uv=vec2(xy.x,1.-xy.y);
}"""
BG="""#version 330
in vec2 uv;
out vec4 frag;
uniform sampler2D graphic;
uniform sampler2DArray footprint;
uniform mat3 camera;
uniform float scale;
uniform float lens;
uniform float cy;
void main(){
    vec2 p=vec2(1920.,1440.)*uv;
    float row=floor(p.y/720.); p.y=mod(p.y,720.);
    float i=floor(p.x/640.);
    vec2 xy=vec2(p.x-640.*i-320.,cy-p.y)/scale;
    vec3 base=vec3(.968,.978,.993);
    float studio=exp(-pow((p.y-418.)/188.,2.));
    base-=vec3(.047,.038,.028)*studio;
    base+=vec3(.009)*exp(-pow((p.y-138.)/175.,2.));
    // Intersect the same camera ray as the geometry pass with the floor.
    vec3 ray=transpose(camera)*vec3(xy,0.);
    vec3 eye=transpose(camera)*vec3(0.,0.,lens);
    float k=(eye.y+14.65)/max(.0001,eye.y-ray.y);
    vec3 hit=eye+(ray-eye)*k;
    vec2 tex=hit.xz/vec2(176.,116.)+.5;
    float contact=texture(footprint,vec3(tex,i+3.*row)).r;
    float feather=1.-smoothstep(291.,320.,abs(xy.x)*scale);
    base=mix(base,vec3(.09,.075,.105),contact*feather);
    float line=abs(abs(p.x-960.)-320.);
    float lineOpacity=(1.-smoothstep(.35,1.5,line))*smoothstep(38.,140.,p.y)*(1.-smoothstep(635.,720.,p.y));
    lineOpacity=max(lineOpacity,1.-smoothstep(.1,1.7,abs(uv.y-.5)*1440.));
    base=mix(base,vec3(.785,.797,.821),lineOpacity);
    vec4 txt=texture(graphic,uv);
    frag=vec4(mix(base,txt.rgb,txt.a),1.);
}"""
def mesh(r,i):
    name=r['id']
    raw=(ROOT/name/'grid.bin').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==r['grid_sha256']
    vox=np.frombuffer(raw,'<u8').reshape(38,52,112).transpose(2,0,1)[:,:,::-1]
    a=np.frombuffer((PUB/'models'/(name+'.mesh')).read_bytes(),np.uint8).reshape(-1,20)
    assert len(a)==r['faces']
    positions=a[:,:12].reshape(-1,4,3)
    norm=np.array([[-1,0,0],[1,0,0],[0,-1,0],[0,1,0],[0,0,-1],[0,0,1]])[a[:,15]]
    colors=a[:,12:15]
    ao=a[:,16:20]
    faces=np.zeros((len(a),4,11),np.float32)
    faces[:,:,:3]=positions;faces[:,:,3:6]=colors[:,None,:];faces[:,:,6:9]=norm[:,None,:]
    faces[:,:,9]=ao;faces[:,:,10]=i
    idx=(np.where((ao[:,0]+ao[:,2]<ao[:,1]+ao[:,3])[:,None],[[0,1,3,1,2,3]],[[0,1,2,0,2,3]])+4*np.arange(len(a))[:,None])
    shadow=np.zeros((176,116))
    for h,sigma,opacity in [(38,7.5,.185),(15,3.6,.36),(8,1.95,.44),(4,1.25,.44),(1,.55,.65)]:
        occupied=np.pad((vox[:,:h,:]>0).any(axis=1).astype(float),32)
        layer=gaussian_filter(occupied,sigma)*opacity
        shadow=1.-(1.-shadow)*(1.-layer)
    return faces,idx,shadow.T
def prep():
    ctx=gl.create_standalone_context(require=330)
    print(ctx.info['GL_RENDERER'],ctx.version_code,flush=True)
    verts=[];idx=[];shadows=[];start=0
    for i,r in enumerate(data):
        vs,ix,sh=mesh(r,i)
        verts.append(vs);idx.append(ix+start);shadows.append(sh)
        start+=len(vs)*4
    vbo=ctx.buffer(np.concatenate(verts).astype('f4').tobytes())
    ibo=ctx.buffer(np.concatenate(idx).astype('u4').tobytes())
    car=ctx.program(vertex_shader=VERT(),fragment_shader=FRAG)
    bg=ctx.program(vertex_shader=SCREEN,fragment_shader=BG)
    vao=ctx.vertex_array(car,[(vbo,'3f 3f 3f 1f 1f','pos','rgb','normal','ao','panel')],index_buffer=ibo)
    plane=ctx.vertex_array(bg,[])
    labels=ctx.texture((W,H),4,overlay().tobytes())
    labels.filter=(gl.NEAREST,gl.NEAREST)
    shadow=ctx.texture_array((176,116,6),1,(np.stack(shadows)*255).round().astype('u1').tobytes())
    shadow.filter=(gl.LINEAR,gl.LINEAR)
    shadow.repeat_x=shadow.repeat_y=False
    bg['graphic']=0;bg['footprint']=1
    samples=min(4,ctx.max_samples)
    target=ctx.framebuffer(color_attachments=[ctx.renderbuffer((W,H),4,samples=samples)],depth_attachment=ctx.depth_renderbuffer((W,H),samples=samples))
    final=ctx.framebuffer(color_attachments=[ctx.renderbuffer((W,H),4)])
    def render(t):
        yaw,pitch,scale,cy=motion(t)
        y=math.radians(yaw);p=math.radians(pitch)
        s,c=math.sin(y),math.cos(y);h,b=math.sin(p),math.cos(p)
        cam=np.array([[c,0,s],[s*h,b,-c*h],[-s*b,h,c*b]],np.float32)
        target.use()
        ctx.clear(1,1,1,1,depth=1.)
        for prog in (bg,car):
            prog['camera'].write(cam.T.copy().tobytes()); prog['scale']=scale;prog['cy']=cy;prog['lens']=780.
        ctx.disable(gl.DEPTH_TEST|gl.CULL_FACE|gl.BLEND)
        labels.use(0);shadow.use(1)
        plane.render(vertices=3)
        ctx.enable(gl.DEPTH_TEST|gl.CULL_FACE)
        vao.render()
        ctx.copy_framebuffer(final,target)
        return final.read(components=4,alignment=1)
    return render
def ease(x):
    x=min(1,max(0,x))
    return x*x*x*(10+x*(6*x-15))
def rotation(t):
    # 6 seconds per quadrant. A short pause gives clean axial views.
    n=math.floor((t+3)/6)
    phase=t+3-n*6
    q=min(1,max(0,(phase-.215)/5.57))
    r=.256
    def ramp(v):return .5*v-.5*r/math.pi*math.sin(v*math.pi/r)
    dist=(ramp(q) if q<r else (1.-r-ramp(1.-q) if q>1.-r else q-r*.5))/(1-r)
    return (n+dist)*90
pitchcurve=PchipInterpolator([-3.18,0,2.7,3.46,5.95,8.95,9.38,12.35,14.87,15.43,18.4,20.82,24.,26.7],
                            [54,22,7.6,5.9,21.5,2.15,2.2,21.2,7.25,6.7,33,54,22,7.6])
def motion(t):
    t=t%DUR
    yaw=rotation(t)
    pitch=float(pitchcurve(t))
    # Slight horizontal dolly to keep the narrower front and rear readable.
    s=abs(math.sin(math.radians(yaw)))
    delta=abs((t+3)%12-6)
    front=math.exp(-(delta/1.78)**2.60)
    profile=math.exp(-((abs((t-3)%12-6))/1.11)**2)
    scale=4.61+.38*s**5+.37*profile+2.60*front+.15*math.exp(-(delta/2.45)**4)
    cy=311+front
    return yaw,pitch,scale,cy
def still(frame):
    return Image.frombytes('RGBA',(W,H),frame,'raw','RGBA',0,-1).convert('RGB')
def preview(times):
    render=prep()
    start=time.time()
    for t in times:
        raw=render(t)
        img=still(raw)
        img.save(DIR/('frame-%04d.png'%round(t*FPS)))
        print(t,motion(t),flush=True)
    print('seconds',time.time()-start)
if __name__=='__main__':
    preview([float(t) for t in sys.argv[1:]] or [0,3,9,15,21])
