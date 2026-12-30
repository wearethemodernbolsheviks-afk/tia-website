// The city is cut, not painted: every surface is covered with short strokes that are thick where there's more light (at night) or less of it (by day).
const VS = `#version 300 es
precision highp float; layout(location=0) in vec3 p; layout(location=1) in vec2 uv; layout(location=2) in vec4 n; layout(location=3) in vec4 d; layout(location=4) in vec4 i; layout(location=5) in vec4 j;
uniform mat4 M; uniform float T; out vec3 P; out vec2 U; out vec3 N; flat out vec4 D; flat out vec4 J;
void main(){ vec3 q=p; vec3 m=n.xyz; float part=floor(d.z*255.+.5); if(j.z>0.&&part>0.&&part<5.){ float s=(part==1.||part==4.)?1.:-1., y=part<3.?.88:1.42, a=sin(T*j.z*6.2832+j.y*6.2832)*s*(part<3.?.55:.38)*min(1.,j.z*.8); float c=cos(a),e=sin(a); q.yz=vec2(y,0.)+mat2(c,e,-e,c)*(q.yz-vec2(y,0.)); }
 if(j.z>0.) q.y+=abs(sin(T*j.z*6.2832+j.y*6.2832))*.045; else if(j.y>0.) q.x+=sin(T*(.5+j.y*.5)+j.y*40.)*.012*q.y;
 q*=j.x; float c=cos(i.w), s=sin(i.w); q.xz=mat2(c,s,-s,c)*q.xz; m.xz=mat2(c,s,-s,c)*m.xz; q+=i.xyz; P=q; U=uv; N=m; D=vec4(floor(d.x*255.+.5),floor(d.y*255.+.5),part,floor(d.w*255.+.5)); J=j; gl_Position=M*vec4(q,1.); }`;
const FS = `#version 300 es
precision highp float; in vec3 P; in vec2 U; in vec3 N; flat in vec4 D; flat in vec4 J; out vec4 O;
uniform vec3 E, G, I, W; uniform vec4 S; uniform float up, T, day, flip, lit, amb, fog, dpr, room; uniform vec4 L[22]; uniform vec3 C[22]; uniform int nL; uniform vec3 beam[2];
float h1(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.y*17.); }
float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
float dash(vec2 p,float h,float a,float px,float sd){ float c=0., r0=floor(p.y/h); for(int k=-1;k<2;k++){ float r=r0+float(k), o=h1(vec2(r,sd)), x=p.x/(h*3.4)+o*7., q=floor(x), g=h1(vec2(q+sd*3.,r)), g2=h1(vec2(r+9.,q-sd)); if(g2>a*5.) continue; float u=abs(fract(x)-.5-(g-.5)*.22)*2./(.72+.5*g2), w=h*(.05+.66*pow(a,.86))*(1.-u*u*u)*(.75+.5*g); float dy=abs(p.y-(r+.5+(g-.5)*.34)*h-(fract(x)-.5)*(g2-.5)*h*.55); c=max(c,clamp((w-dy)/px+.5,0.,1.)); } return c; }
float hatch(vec2 p,float a,float sd){ if(a<.012) return 0.; vec2 X=dFdx(p),Y=dFdy(p); float px=max(length(vec2(X.y,Y.y)),.35*length(vec2(X.x,Y.x)))+1e-5; a=min(a,1.); float k=log2(px*4.6*dpr), b=floor(k), t=smoothstep(.35,.65,k-b); float r=0.; if(t<1.) r=mix(r,dash(p,exp2(b),a,px,sd),1.-t); if(t>0.) r+=t*dash(p,exp2(b+1.),a,px,sd+3.); return r; }
float line(float d,float w){ return clamp((w-abs(d))/max(fwidth(d),1e-5)+.5,0.,1.); }
void main(){
 if(D.x>=30.){ // the sky, on a screen-sized sheet
  vec3 v=normalize(P-E); float e=v.y, az=atan(v.z,v.x); vec2 s=vec2(az*42.,e*60.); vec2 vq=v.xz/(.35+abs(e)); float cl=ns(vq*1.7+vec2(T*.006,e*3.))*.65+ns(vq*4.1-vec2(T*.008,0.))*.35; float a=mix(.10+.34*smoothstep(.42,.8,cl)*smoothstep(-.02,.2,e),.015+.10*smoothstep(.5,.85,cl),flip); vec3 tint=W; float hz=exp(-abs(e)*9.); if(flip>.5) a+=.12*hz*lit;
  for(int k=0;k<2;k++) if(beam[k].z>0.){ vec2 b=vec2(cos(beam[k].x),sin(beam[k].x)); float da=az-beam[k].x; da=abs(atan(sin(da),cos(da))); float cone=.02+.035*max(e,0.)/.5; vec2 q=vec2(da*cos(asin(clamp(e,-1.,1.))),0.); float along=max(e-.0,0.); float g=1.-smoothstep(cone*.35,cone,abs(q.x-along*beam[k].y)); a+=g*beam[k].z*exp(-e*2.2)*.8; }
  float c=hatch(s+vec2(0.,ns(vq*3.+7.)*2.2),a,5.); vec3 col=mix(G,mix(I,tint,step(.5,flip)),c); O=vec4(col,1.); return; }
 vec3 n=normalize(N); if(dot(n,E-P)<0.) n=-n; float dist=length(P-E), st=D.x, id=D.y; vec3 V=(P-E)/dist; float al=.72, solid=0.; vec3 em=vec3(0.); float edge=0., glow=0.; vec2 q=U; float sd=mod(id,17.); vec3 hue=W; float dark=0.;
 if(st==0.){ al=.46+.16*ns(P.xz*.6); q=P.xz; sd=1.; }
 else if(st==1.){ q=vec2(P.x*.8+P.z*.6,P.z*.8-P.x*.6); q.y+=ns(P.xz*.12+T*.12)*2.2; al=.30+.3*ns(vec2(q.x*.05,q.y*.5+T*.25)); sd=2.; }
 else if(st==2.||st==4.||st==9.){ // walls with windows
  float pt=2.+D.z*.02, fh=st==4.?7.2:3.7, g0=st==4.?1.2:4.7, hh=(st==4.)?4.4:2.1, ww=st==4.?.95:.58; al=(st==4.?.66:.56+.36*h1(vec2(id,3.)));
  float bu=U.x/pt, bay=floor(bu), cu=(fract(bu)-.5)*pt, fl=floor((U.y-g0)/fh), cv=mod(U.y-g0,fh)-(st==4.?1.1:.8); float fw=fwidth(U.x)+fwidth(U.y); float inw; bool up=U.y>g0&&U.y<D.w-1.1;
  if(up) inw=min(ww-abs(cu),min(cv,hh-cv)); else { inw=U.y<g0?min((D.z>0.&&st==2.&&id>127.?pt*.40:.62)-abs(cu),min(U.y-.5,3.5-U.y)):-1.; fl=-1.; }
  float win=clamp(inw/fw+.5,0.,1.), frame=line(inw+.14,.05), far=smoothstep(.34,.9,fw/pt*2.4); win=mix(win,up?.30:.22,far); float lk=(id==255.&&day<.5)?.92:(fl<0.?(id>127.&&id<200.?lit*2.2:lit*.4):lit)*(st==4.?1.3:1.); float r=h1(vec2(bay+id*7.3,fl*3.1+id)); float on=step(r,lk); on=mix(on,lk,far);
  float mull=max(line(cu,.05),line(cv-hh*.62,.05))*(1.-far); edge=frame*.7*(1.-far); glow=win*on*(1.-mull*.8)*(.62+.38*h1(vec2(bay,fl+id))); hue=mix(vec3(1.,.70,.30),vec3(1.,.85,.58),h1(vec2(id,bay))); dark=win*(1.-on);
  edge=max(edge,line(U.y-D.w,.09)*.9); edge=max(edge,max(line(U.y-g0+.15,.05)*.6,line(U.y-D.w+1.,.05)*.5)); if(st==4.){ float co=(1.-smoothstep(.16,.34,abs(fract(bu+.5)-.5)*pt))*step(g0,U.y); al+=.28*co; edge=max(edge,line(abs(fract(bu+.5)-.5)*pt-.36,.03)*step(g0,U.y)*(1.-far)*.7); } if(fw>.5) edge*=.6; q=vec2(U.y,U.x); if(mod(id,2.)<1.) q=U; }
 else if(st==3.){ al=.30+.15*h1(vec2(id,9.)); }
 else if(st==5.) al=.66; else if(st==6.) { al=1.; } else if(st==7.) al=.15+.1*h1(vec2(id,J.y*50.)); else if(st==8.) al=.95; else if(st==10.) { al=.3; q=P.xz*vec2(1.,1.3); sd=4.; } else if(st==11.) al=.4; else if(st==12.) al=.26; else if(st==13.) al=.7; else if(st==16.) al=.42;
 float t=0.; vec3 tint=vec3(0.); float d0=day*(.40+.42*max(n.y,0.)+.42*max(dot(n,normalize(vec3(-.5,.45,.62))),0.)); t+=d0; float a0=amb*(.45+.55*max(n.y,0.)+.35*max(dot(n,vec3(-.6,.3,.7)),0.)); t+=a0; tint+=W*(d0+a0);
 bool wet=(st==0.||st==1.)&&n.y>.5; vec3 R=reflect(V,vec3(0.,1.,0.));
 for(int k=0;k<nL;k++){ vec3 l=L[k].xyz-P; float d=length(l); float f=L[k].w/(1.+d*d*.045)*(1.-smoothstep(30.,75.,d)); if(f<.004&&!wet) continue; float v=f*(.28+.9*max(dot(n,l/d),0.)); if(wet){ vec3 m=L[k].xyz-E; vec2 dir=normalize(m.xz), rel=P.xz-E.xz; float al2=dot(rel,dir), ac=dot(rel,vec2(-dir.y,dir.x)); float hit=length(m.xz)*E.y/(E.y+abs(L[k].y-P.y)+.01); float w=.25+.018*al2; v+=exp(-ac*ac/(w*w))*exp(-pow((al2-hit)/(hit*.55+3.),2.))*min(L[k].w,2.)*(st==1.?1.1:.55)*(.5+.5*ns(vec2(ac*2.,al2*1.6+T))); } t+=v; tint+=C[k]*v; }
 tint=tint/max(t,.001); t*=al; if(up>0.){ float m=st==0.?(day>.5?.8:.62):st==1.?(day>.5?.18:.02):st==10.?(day>.5?.42:.2):st==3.?(day>.5?.52:.16):(day>.5?.1:.3); t=mix(t,m,up); } float f=1.-exp(-dist*dist/(fog*fog)); f=room>.5?0.:f;
 if(st==10.) t*=1.; if(st==6.) { glow=1.; hue=D.y>1.?vec3(1.,.24,.08):vec3(1.,.78,.42); }
 float cell=h1(floor(P.xz*.35)+floor(P.y*.4)); bool night=flip>=1.||cell<flip; vec3 col;
 if(!night){ float ink=clamp(.98-t*1.42,0.,1.)*.86; if(st==2.||st==4.) ink*=.72; float c=hatch(q,ink*(1.-f*.75),sd); c=max(c,edge*.85); vec3 k=I; if(st==14.) { k=vec3(.82,.10,.04); c=max(c,.88); } if(st==8.) c*=.35; col=mix(G,mix(k,G,f*.72),c); col=mix(col,mix(I,G,.06+f*.7),dark*.93); if(glow>0.) col=mix(col,vec3(1.,.93,.72),glow*.8*(1.-f)); }
 else { float a=clamp(t*1.18,0.,1.)*(1.-dark*.85); float c=hatch(q,pow(a,.82)*(1.-f),sd); vec3 k=mix(tint,vec3(1.),.06); if(st==14.) { k=vec3(1.,.16,.06)*max(.5,min(1.,t*3.)); c=max(c,.55*(1.-f)); } col=mix(G,k,c); col=mix(col,W*.62,edge*(.20+.5*min(t,1.))*(1.-f)*(1.-glow)); col=mix(col,hue,glow*(1.-f*.72)); }
 O=vec4(col,1.); }`;
function engine(cv) {
  const gl = cv.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance' }); if (!gl) return null;
  const pr = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(pr, o); } gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(pr)); gl.useProgram(pr);
  const loc = {}, u = (n) => loc[n] ??= gl.getUniformLocation(pr, n); gl.enable(gl.DEPTH_TEST);
  const mesh = (b, inst = 0) => { const va = gl.createVertexArray(); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, b.data(), gl.STATIC_DRAW); [[0, 3, gl.FLOAT, false, 0], [1, 2, gl.FLOAT, false, 12], [2, 4, gl.BYTE, true, 20], [3, 4, gl.UNSIGNED_BYTE, true, 24]].forEach(([l, n, t, z, o]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, t, z, 28, o); }); const m = { va, n: b.n, k: 0 };
    if (inst) { m.arr = new Float32Array(inst * 8); m.buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, m.buf); gl.bufferData(gl.ARRAY_BUFFER, m.arr.byteLength, gl.DYNAMIC_DRAW); [4, 5].forEach((l, q) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 4, gl.FLOAT, false, 32, q * 16); gl.vertexAttribDivisor(l, 1); }); } gl.bindVertexArray(null); return m; };
  const load = (m, k) => { m.k = k; if (k) { gl.bindBuffer(gl.ARRAY_BUFFER, m.buf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, m.arr, 0, k * 8); } };
  const draw = (m) => { if (m.buf && !m.k) return; gl.bindVertexArray(m.va); if (m.buf) gl.drawArraysInstanced(gl.TRIANGLES, 0, m.n, m.k); else { gl.vertexAttrib4f(4, 0, 0, 0, 0); gl.vertexAttrib4f(5, 1, 0, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, m.n); } };
  return { gl, u, mesh, load, draw };
}
const persp = (f, a, n, r) => { const t = 1 / Math.tan(f / 2); return [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (r + n) / (n - r), -1, 0, 0, 2 * r * n / (n - r), 0]; }, mul = (a, b) => { const o = Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
// yaw 0 looks north; it turns clockwise like a compass
const view = (e, yaw, pitch) => { const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), f = [sy * cp, sp, -cy * cp], s = [cy, 0, sy], u = [-sy * sp, cp, cy * sp]; return [s[0], u[0], -f[0], 0, s[1], u[1], -f[1], 0, s[2], u[2], -f[2], 0, -(s[0] * e[0] + s[2] * e[2]), -(u[0] * e[0] + u[1] * e[1] + u[2] * e[2]), f[0] * e[0] + f[1] * e[1] + f[2] * e[2], 1]; };
