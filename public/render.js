import * as T from './lib/three.module.min.js';
const clamp=(n,lo,hi)=>Math.min(hi,Math.max(lo,n));
const shades=[.945,.88,.68,1.065,.87,.965], cavity=[1,.93,.85,.77];
const getLight=(f,a)=>shades[f]*cavity[a];
const srgb=n=>n<.04045?n/12.92:((n+.055)/1.055)**2.4;
const lut=Array.from({length:6},(_,f)=>Array.from({length:4},(_,a)=>Float32Array.from({length:256},(_,i)=>srgb(Math.min(1,getLight(f,a)*i/255)))));
const normals=[[-1,0,0],[1,0,0],[0,-1,0],[0,1,0],[0,0,-1],[0,0,1]];
const range=[0,1,2,3];
function makeMesh(buf){
  const nf=buf.length/20,pos=new Float32Array(nf*12),colors=new Float32Array(pos.length),ind=new Uint32Array(nf*6);
  for(let i=0;i<nf;i++){
    const s=i*20,k=i*4;
    for(let v=0;v<4;v++){
      const m=(k+v)*3,idx=s+3*v,table=lut[buf[s+15]][buf[s+16+v]];
      pos[m]=buf[idx]-56;pos[m+1]=buf[idx+1];pos[m+2]=buf[idx+2]-26;
      for(let q=0;q<3;q++) colors[m+q]=table[buf[s+12+q]];
    }
    const flip=buf[s+16]+buf[s+18]<buf[s+17]+buf[s+19];
    ind.set(flip?[k,k+1,k+3,k+1,k+2,k+3]:[k,k+1,k+2,k,k+2,k+3],i*6);
  }
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('color',new T.BufferAttribute(colors,3));
  g.setIndex(new T.BufferAttribute(ind,1));
  return new T.Mesh(g,new T.MeshBasicMaterial({vertexColors:true}));
}
const axes=(yaw,pitch)=>{
  const s=Math.sin(yaw),c=Math.cos(yaw),h=Math.sin(pitch),l=Math.cos(pitch);
  return {right:[c,0,s],down:[-s*h,-l,c*h],toward:[-s*l,h,c*l]};
};
function paint2d(canvas,buf,shadow,width,height,world,cy,yaw,pitch){
  const ctx=canvas.getContext('2d'), k=width/world;
  const {right:r,down:d,toward:v}=axes(yaw,pitch);
  const half=width/2,mid=height*cy,dot=(a,x,y,z)=>a[0]*x+a[1]*y+a[2]*z;
  ctx.clearRect(0,0,width,height);
  if(pitch>.01){
    ctx.save();ctx.setTransform(r[0]*k,d[0]*k,r[2]*k,d[2]*k,half,mid-14.5*d[1]*k);
    ctx.drawImage(shadow,-88,-58,176,116);ctx.restore();
  }
  const visible=normals.map(n=>dot(n,...v)>1e-6);
  const items=[];
  for(let i=0;i<buf.length;i+=20){
    const side=buf[i+15]; if(!visible[side])continue;
    items.push([i,dot(v,buf[i]+buf[i+6],buf[i+1]+buf[i+7],buf[i+2]+buf[i+8])]);
  }
  items.sort((a,b)=>a[1]-b[1]);ctx.lineJoin='round';ctx.lineWidth=.78;
  for (let j=0;j<items.length;j++){
    const i=items[j][0], shade=shades[buf[i+15]]*(1-.018*(buf[i+16]+buf[i+17]+buf[i+18]+buf[i+19]));
    const color='rgb('+Math.round(buf[i+12]*shade)+','+Math.round(buf[i+13]*shade)+','+Math.round(buf[i+14]*shade)+')';
    ctx.fillStyle=color;ctx.strokeStyle=color;ctx.beginPath();
    for(let q=i;q<i+12;q+=3){
      const x=buf[q]-56,y=buf[q+1]-14.5,z=buf[q+2]-26;
      ctx.lineTo(half+k*dot(r,x,y,z),mid+k*dot(d,x,y,z));
    }
    ctx.closePath();ctx.fill();ctx.stroke();
  }
}
export async function renderer(canvas,id){
  const shadow=new Image();
  shadow.src='models/'+id+'-shadow.png';
  const [res]=await Promise.all([fetch('models/'+id+'.mesh'),shadow.decode()]);
  if(!res.ok)throw Error('Geometry missing');
  const buf=new Uint8Array(await res.arrayBuffer());
  const options={alpha:true,antialias:true,powerPreference:'low-power',preserveDrawingBuffer:true};
  const gl=canvas.getContext('webgl2',options);
  const camera=new T.OrthographicCamera(-64,64,48,-48,.1,600),scene=new T.Scene();
  let engine;
  if(gl){
    engine=new T.WebGLRenderer({...options,canvas,context:gl});
    engine.setClearColor(0x000000,0);
    const texture=new T.Texture(shadow);texture.colorSpace=T.SRGBColorSpace;texture.needsUpdate=true;
    const shade=new T.Mesh(new T.PlaneGeometry(176,116),new T.MeshBasicMaterial({map:texture,transparent:true,depthWrite:false}));
    shade.rotation.x=-Math.PI/2;shade.position.y=-.04;
    scene.add(shade,makeMesh(buf));
  }
  canvas.dataset.render=gl?'webgl':'canvas';
  return ({yaw,pitch,zoom})=>{
    const w=canvas.clientWidth,h=canvas.clientHeight;
    if(!w||!h)return;
    const dpr=Math.min(2.5,Math.max(window.devicePixelRatio, w<800?2:1.25));
    const width=Math.round(w*dpr),height=Math.round(h*dpr);
    if(canvas.width!==width || canvas.height!==height) {
      if(engine)engine.setSize(width,height,false);
      else{canvas.width=width;canvas.height=height}
    }
    const cy=document.body.classList.contains('focusMode')?.48:.556;
    const world=Math.max(127,((Math.cos(pitch)*35+Math.sin(pitch)*(50*Math.abs(Math.cos(yaw))+110*Math.abs(Math.sin(yaw))))+19)*w/h)/zoom;
    if(!engine)return paint2d(canvas,buf,shadow,width,height,world,cy,yaw,pitch);
    const half=world/2,span=world*h/w;
    camera.left=-half;camera.right=half;camera.top=span*cy;camera.bottom=span*(cy-1);
    const [x,y,z]=axes(yaw,pitch).toward;
    camera.position.set(x*220,14.5+y*220,z*220);
    camera.lookAt(0,14.5,0);camera.updateProjectionMatrix();
    engine.render(scene,camera);
  };
}
