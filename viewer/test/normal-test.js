async page=>page.evaluate(()=>{
 const glsl=g.getAttachedShaders(mesh.p).map(s=>g.getShaderSource(s)).find(s=>s.includes("vec3 ceramicNormal"));
 const fn=glsl.slice(glsl.indexOf("vec3 ceramicNormal"),glsl.indexOf("out vec4 color")).replace("texture(reliefMap,uv0).xyz","vec3(128.,218.,218.)/255.");
 const p=program("out vec3 P;void main(){ P=vec3(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.);gl_Position=vec4(P,1.);}",
 "in vec3 P;vec2 uv0;uniform float flip;const float reliefScale=1.;"+fn+"out vec4 color;void main(){uv0=P.xy*vec2(flip,-1.);color=vec4(.5+.5*ceramicNormal(vec3(0.,0.,1.)),1.);}");
 g.bindFramebuffer(g.FRAMEBUFFER,null);g.bindVertexArray(null);g.disable(g.DEPTH_TEST);g.useProgram(p.p);
 const out=[];
 for(const flip of [1,-1]){
  g.uniform1f(p.flip,flip);g.drawArrays(g.TRIANGLES,0,3);
  const a=new Uint8Array(4);g.readPixels(10,10,1,1,g.RGBA,g.UNSIGNED_BYTE,a);
  out.push([...a]);if(a[1]<216||a[2]<216)throw Error(String(a));
 }
 dirty=true;return out
})
