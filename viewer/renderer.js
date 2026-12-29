const add=(a,b)=>a.map((v,i)=>v+b[i]), sub=(a,b)=>a.map((v,i)=>v-b[i]), mul=(a,s)=>a.map(v=>v*s);
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0), cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const norm=a=>mul(a,1/(Math.hypot(...a)||1)), mix=(a,b,t)=>add(a,mul(sub(b,a),t)), clamp=(v,l,h)=>Math.max(l,Math.min(v,h));
const gl=canvas.getContext('webgl2',{alpha:false,antialias:true,powerPreference:'high-performance'});
if(!gl)throw Error(tr('WebGL 2 is unavailable. Open this file in a current browser with hardware acceleration enabled.'));
const g=gl,up=[0,1,0],sun=norm([-0.38,0.84,0.5]);
const slow=/swiftshader|llvmpipe/i.test(g.getExtension('WEBGL_debug_renderer_info')?g.getParameter(37446):'');
const S=Math.min(slow?2048:4096,g.getParameter(g.MAX_TEXTURE_SIZE));
function program(v,f){
 const p=g.createProgram();
 for(const [type,src] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){
  const shader=g.createShader(type);g.shaderSource(shader,'#version 300 es\nprecision highp float;\n'+src);g.compileShader(shader);
  if(!g.getShaderParameter(shader,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(shader));
  g.attachShader(p,shader);g.deleteShader(shader);
 }
 g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
 let loc={};for(let i=0;i<g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i++){let n=g.getActiveUniform(p,i).name;loc[n]=g.getUniformLocation(p,n)}
 return {p,...loc};
}
const lightSrc=`
uniform vec3 sun;
vec3 projectSun(vec3 p){
 vec3 r=normalize(cross(vec3(0,1,0),sun)), u=cross(sun,r);
 p-=vec3(290,10,0);
 return vec3(dot(p,r)/735.,dot(p,u)/640.,-dot(p,sun)/645.);
}`;
const projection=`
uniform vec3 eye,rightV,upV,front;
uniform vec2 lens;
uniform float mirror,mirrorLevel;
vec4 project(vec3 p){
 p.y=mirrorLevel+(p.y-mirrorLevel)*mirror;
 vec3 q=p-eye;float d=dot(q,front);
 return vec4(dot(q,rightV)/lens.x,dot(q,upV)/lens.y,d*1.0001-.300015,d);
}`;
const atmosphere=`
vec3 sky(vec3 d){
 float v=pow(clamp(d.y,0.,1.),.52);
 vec3 c=mix(vec3(.91,.957,1.),vec3(.21,.57,.84),v);
 return c+vec3(.25,.213,.16)*pow(max(0.,dot(d,sun)),16.);
}`;
const shade=program(lightSrc+`
layout(location=0) in vec3 pos;
uniform vec3 offset;
void main(){gl_Position=vec4(projectSun(pos+offset),1.);}`, 'void main(){}');
const back=program(`
out vec2 uv;
void main(){uv=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(uv,1.,1.);}`,
lightSrc+projection+atmosphere+`
in vec2 uv;out vec4 color;
void main(){
 vec3 d=normalize(front+rightV*uv.x*lens.x+upV*uv.y*lens.y);d.y*=mirror;
 vec3 c=sky(d);
 if(d.y<0. && mirror>0.){
   float t=(eye.y+1.15)/max(-d.y,.0001);
   vec2 world=(eye.xz+d.xz*t)/50.;
   vec2 cell=abs(fract(world+.5)-.5)/max(fwidth(world),vec2(.0001));
   float grid=1.-min(1.,min(cell.x,cell.y));
   c=mix(vec3(.694,.784,.814)-.035*grid,c,1.-exp(-t*.00069));
 }
 color=vec4(c,1.);
}`);
const mesh=program(lightSrc+projection+`
layout(location=0) in vec3 pos;
layout(location=1) in vec3 normal;
layout(location=2) in vec2 texcoord;
out vec2 uv0;
uniform vec3 offset;
out vec3 P,N,L;
void main(){uv0=texcoord;P=pos+offset;N=normal;L=.5+.5*projectSun(P);gl_Position=project(P);}`,
projection+lightSrc+atmosphere+`
precision highp sampler2DShadow;
in vec3 P,N,L;
in vec2 uv0;
uniform sampler2D tileMap,reliefMap;
uniform bool tiled,relief;
uniform float reliefScale;
// Use the UV Jacobian so mirrored islands also have the correct bitangent.
vec3 ceramicNormal(vec3 n){
 vec3 px=dFdx(P),py=dFdy(P);
 vec2 ux=dFdx(uv0),uy=dFdy(uv0);
 float det=ux.x*uy.y-ux.y*uy.x;
 vec3 local=texture(reliefMap,uv0).xyz*2.-1.;
 vec3 tangent=(px*uy.y-py*ux.y)*sign(det);
 tangent-=n*dot(n,tangent);
 if(dot(tangent,tangent)<1.e-20)return n;
 tangent=normalize(tangent);
 // Our PNG encodes relief toward image top as +Y. UV +V points down.
 vec3 bitangent=cross(n,tangent)*sign(det*dot(cross(px,py),n));
 return normalize(n*local.z+(local.x*tangent-local.y*bitangent)*reliefScale);
}
out vec4 color;
uniform sampler2DShadow depthMap;
uniform sampler2D reflection;
uniform vec4 albedo;
uniform vec2 surface,screen;
uniform bool water,reflecting;
float visibility(float n){
 vec3 s=vec3(L.xy,L.z-(.00012+.00036*(1.-n)));
 vec2 t=.7/vec2(textureSize(depthMap,0));
 return .25*(texture(depthMap,s+vec3(t,0.))+texture(depthMap,s-vec3(t,0.))+texture(depthMap,s+vec3(t.x,-t.y,0.))+texture(depthMap,s+vec3(-t.x,t.y,0.)));
}
void main(){
 if(mirror<0. && P.y<mirrorLevel+.03)discard;
 vec3 V=eye;V.y=mirrorLevel+(V.y-mirrorLevel)*mirror;V-=P;
 float dist=length(V);V/=dist;
 // Mirroring reverses triangle winding. Keep the lining opaque and plain.
 bool exterior=gl_FrontFacing==(mirror>0.);
 vec3 n=normalize(N);if(relief&&exterior)n=ceramicNormal(n);if(dot(n,V)<0.)n=-n;
 float ndl=max(0.,dot(n,sun)),shadow=visibility(ndl);
 float metal=surface.x,rough=surface.y;
 vec3 ambient=mix(vec3(.23,.27,.325),vec3(.49,.57,.66),n.y*.5+.5);
 vec3 diffuse=ambient+vec3(.62,.60,.54)*ndl*shadow;
 float gloss=pow(max(0.,dot(n,normalize(sun+V))),mix(145.,9.,rough));
 vec3 refl=reflect(-V,n);
 float fres=pow(1.-clamp(dot(n,V),0.,1.),4.);
 vec3 pigment=tiled?(exterior?texture(tileMap,uv0).rgb:vec3(.68,.70,.72)):vec3(1.);
 vec3 rgb=albedo.rgb*pigment*diffuse;
 rgb+=shadow*gloss*mix(.18,.68,metal)*(1.-rough);
 rgb=mix(rgb,sky(refl)*(.42+.44*max(0.,refl.y)),(.26*metal+.19*fres)*(1.-rough));
 rgb=pow(max(rgb,vec3(0.))/(1.+.135*rgb),vec3(.4545));
 if(water){
   vec3 tint=mirrorLevel>1.?pow(albedo.rgb,vec3(.5))*mix(.56,1.08,shadow):mix(vec3(.04,.44,.53),vec3(.18,.77,.81),shadow);
   vec2 wave=.00065*vec2(sin(P.z*4.3+P.x*.66),cos(P.z*2.7-P.x*.9));
   vec3 image=reflecting?texture(reflection,gl_FragCoord.xy/screen+wave).rgb:sky(refl);
   rgb=mix(tint,image,.29+.47*fres);
 }
 float haze=1.-exp(-max(0.,dist-85.)*.00034);
 color=vec4(mix(rgb,vec3(.85,.925,.97),haze),albedo.a);
}`);
let draws=[],buffers=[],maps=[],shadowTex,shadowFB,mirrorTex=[],mirrorFB=[],mirrorDepth,mw,mh;
function tex(width,height,depth){
 const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);
 for(let key of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(g.TEXTURE_2D,key,g.LINEAR);
 for(let key of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,key,g.CLAMP_TO_EDGE);
 g.texStorage2D(g.TEXTURE_2D,1,depth?g.DEPTH_COMPONENT24:g.RGBA8,width,height);
 if(depth)g.texParameteri(g.TEXTURE_2D,g.TEXTURE_COMPARE_MODE,g.COMPARE_REF_TO_TEXTURE);
 return t;
}
function target(width,height){
 if(mw===width&&mh===height)return;
 mw=width;mh=height;
 for(const t of mirrorTex)g.deleteTexture(t);
 for(const fb of mirrorFB)g.deleteFramebuffer(fb);
 if(mirrorDepth)g.deleteRenderbuffer(mirrorDepth);
 g.activeTexture(g.TEXTURE1);
 mirrorDepth=g.createRenderbuffer();g.bindRenderbuffer(g.RENDERBUFFER,mirrorDepth);g.renderbufferStorage(g.RENDERBUFFER,g.DEPTH_COMPONENT24,mw,mh);
 for(let i=0;i<2;i++){
  mirrorTex[i]=tex(mw,mh,false);mirrorFB[i]=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,mirrorFB[i]);
  g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,mirrorTex[i],0);
  g.framebufferRenderbuffer(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.RENDERBUFFER,mirrorDepth);
  if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error(tr('Reflection buffer unavailable'));
 }
}
function draw(d,p){
 g.bindVertexArray(d.vao);g.uniform3fv(p.offset,d.offset);g.drawElements(g.TRIANGLES,d.count,d.type,0)
}
function bake(){
 if(!shadowFB){
  g.activeTexture(g.TEXTURE0);shadowTex=tex(S,S,true);shadowFB=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,shadowFB);
  g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,shadowTex,0);
  g.drawBuffers([g.NONE]);g.readBuffer(g.NONE);
  if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error(tr('Shadow buffer unavailable'));
 }
 g.bindFramebuffer(g.FRAMEBUFFER,shadowFB);g.viewport(0,0,S,S);g.enable(g.DEPTH_TEST);g.clear(g.DEPTH_BUFFER_BIT);
 g.useProgram(shade.p);g.uniform3fv(shade.sun,sun);g.enable(g.POLYGON_OFFSET_FILL);g.polygonOffset(1.3,1.8);
 for(const d of draws)if(!d.water&&d.color[3]===1)draw(d,shade);
 g.disable(g.POLYGON_OFFSET_FILL);g.bindFramebuffer(g.FRAMEBUFFER,null);
}
async function loadModel(detail){
 const packed=$(detail+'Data').textContent.trim();
 const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(packed):Uint8Array.from(atob(packed),c=>c.charCodeAt(0));
 const file=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const n=new DataView(file).getUint32(12,true),doc=JSON.parse(new TextDecoder().decode(new Uint8Array(file,20,n)));
 for(const d of draws)g.deleteVertexArray(d.vao);for(const b of buffers)g.deleteBuffer(b);draws=[];buffers=[];
 for(const tex of maps)g.deleteTexture(tex);
 maps=[];
 const normalIds=new Set(doc.materials.filter(m=>m.normalTexture).map(m=>doc.textures[m.normalTexture.index].source));
 const anisotropy=g.getExtension('EXT_texture_filter_anisotropic');
 for(const [id,img] of (doc.images||[]).entries()){
  const v=doc.bufferViews[img.bufferView],raw=new Uint8Array(file,n+28+(v.byteOffset||0),v.byteLength);
  const bitmap=await createImageBitmap(new Blob([raw],{type:img.mimeType}),{colorSpaceConversion:'none',premultiplyAlpha:'none'});
  const texture=g.createTexture();maps.push(texture);
  g.activeTexture(g.TEXTURE2);g.bindTexture(g.TEXTURE_2D,texture);
  g.texImage2D(g.TEXTURE_2D,0,normalIds.has(id)?g.RGBA8:g.SRGB8_ALPHA8,g.RGBA,g.UNSIGNED_BYTE,bitmap);
  bitmap.close();g.generateMipmap(g.TEXTURE_2D);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
  if(anisotropy)g.texParameterf(g.TEXTURE_2D,anisotropy.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,g.getParameter(anisotropy.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
 }
 const lookup=link=>link?maps[doc.textures[link.index].source]:null;
 function upload(id,slot){
  const a=doc.accessors[id],v=doc.bufferViews[a.bufferView],b=g.createBuffer(),kind=slot<0?g.ELEMENT_ARRAY_BUFFER:g.ARRAY_BUFFER;
  buffers.push(b);g.bindBuffer(kind,b);g.bufferData(kind,new Uint8Array(file,n+28+(v.byteOffset||0),v.byteLength),g.STATIC_DRAW);
  if(slot>=0){g.enableVertexAttribArray(slot);g.vertexAttribPointer(slot,slot===2?2:3,g.FLOAT,false,v.byteStride||0,a.byteOffset||0)}
  return a;
 }
 for(const node of doc.nodes){
  if(node.rotation||node.scale||node.matrix)throw Error(tr('This viewer expects translation-only campus nodes.'));
  for(const p of doc.meshes[node.mesh].primitives){
   const vao=g.createVertexArray();g.bindVertexArray(vao);
   upload(p.attributes.POSITION,0);upload(p.attributes.NORMAL,1);
   const idx=upload(p.indices,-1),m=doc.materials[p.material],s=m.pbrMetallicRoughness;
   if(p.attributes.TEXCOORD_0!==undefined)upload(p.attributes.TEXCOORD_0,2);
   else if(s.baseColorTexture||m.normalTexture)throw Error(tr('Missing UV coordinates on ')+m.name);
   draws.push({vao,name:node.name,tile:lookup(s.baseColorTexture),relief:lookup(m.normalTexture),strength:m.normalTexture?.scale??1,count:idx.count,type:idx.componentType,offset:node.translation||[0,0,0],color:s.baseColorFactor||[1,1,1,1],surf:[s.metallicFactor??1,s.roughnessFactor??1],water:['Reflecting basins','Lago vivo','Ocean pools'].includes(m.name),park:/^ocean/.test(node.name)});
  }
 }
 draws.sort((a,b)=>b.color[3]-a.color[3]);bake();
}
function lensScale(aspect){return .48*Math.max(1,1.32/aspect)}
function render(cam,moving){
 const ratio=Math.min(devicePixelRatio,1.75,Math.sqrt((moving&&slow?410000:3200000)/(innerWidth*innerHeight)));
 const w=Math.max(2,Math.round(innerWidth*ratio)),h=Math.max(2,Math.round(innerHeight*ratio));
 if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
 const f=norm(sub(cam.at,cam.eye)),r=norm(cross(f,up)),u=cross(r,f),aspect=w/h,scale=lensScale(aspect);
 const reflect=!(slow&&moving);
 target(Math.ceil(w*.52),Math.ceil(h*.52));
 function setup(p,mirror){
  g.useProgram(p.p);g.uniform3fv(p.eye,cam.eye);g.uniform3fv(p.sun,sun);g.uniform3fv(p.rightV,r);g.uniform3fv(p.upV,u);g.uniform3fv(p.front,f);g.uniform2f(p.lens,scale*aspect,scale);g.uniform1f(p.mirror,mirror);
 }
 for(const plane of (reflect?[0,1,-1]:[-1])){
  const mirror=plane>=0,pass=mirror?-1:1;
  g.bindFramebuffer(g.FRAMEBUFFER,mirror?mirrorFB[plane]:null);g.viewport(0,0,mirror?mw:w,mirror?mh:h);
  g.clear(g.DEPTH_BUFFER_BIT);g.disable(g.DEPTH_TEST);g.bindVertexArray(null);setup(back,pass);g.drawArrays(g.TRIANGLES,0,3);
  g.enable(g.DEPTH_TEST);setup(mesh,pass);
  g.uniform2f(mesh.screen,w,h);g.uniform1i(mesh.reflecting,reflect&&!mirror);
  g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,shadowTex);g.uniform1i(mesh.depthMap,0);
  g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,null);g.uniform1i(mesh.reflection,1);
  g.uniform1i(mesh.tileMap,2);g.uniform1i(mesh.reliefMap,3);
  let blending=false;
  for(const d of draws){
   if(mirror&&d.water)continue;
   if(d.color[3]<1&&!blending){g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);g.depthMask(false);blending=true}
   if(d.water&&reflect){
    g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,mirrorTex[+d.park]);
   }
   g.uniform1f(mesh.mirrorLevel,mirror?4*plane:(d.park?4:0));
   g.uniform1i(mesh.tiled,!!d.tile);g.uniform1i(mesh.relief,!!d.relief);
   if(d.tile){g.activeTexture(g.TEXTURE2);g.bindTexture(g.TEXTURE_2D,d.tile)}
   if(d.relief){g.activeTexture(g.TEXTURE3);g.bindTexture(g.TEXTURE_2D,d.relief);g.uniform1f(mesh.reliefScale,d.strength)}
   g.uniform4fv(mesh.albedo,d.color);g.uniform2fv(mesh.surface,d.surf);g.uniform1i(mesh.water,d.water);draw(d,mesh)
  }
  g.disable(g.BLEND);g.depthMask(true);
 }
}
