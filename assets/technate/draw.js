/* The picture behind Technate. One shader engraves everything in lines: the handle, the continent, the planet, the sun in its mirrors, the stars. */
window.TechnateDraw = function (cv, hc) {
  'use strict';
  var gl = cv.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' }); if (!gl) return null;
  var FS = `
precision highp float;
uniform vec2 R; uniform vec3 C; uniform float T, SPIN, LAY, MIXT, HOUR, ZOOM, SUNC, EXPL, TRAD, FIGHT, ALL, HC, DARK, PULSE; uniform vec2 LL; uniform int SA, SB;
uniform vec3 REG[18]; uniform sampler2D E;
#define PI 3.14159265
vec3 RED, INK, CRE, YEL, ICE, PNK;
float px;
float h1(float n){return fract(sin(n*127.1)*43758.5453);}
float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float ln(float d,float w){return clamp((w-abs(d))/px+.5,0.,1.);}
// a line screen: u counts lines, t is how thick (0 to 1), g is how far u moves in one pixel
float scr(float u,float t,float g){float d=abs(fract(u)-.5);return clamp((t*.5-(.5-d))/max(g,1e-4)+.5,0.,1.);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}

vec4 wheel(vec2 p){
  float r=length(p),a=atan(p.y,p.x);vec3 c=RED;float al=0.;
  // the handle, always in the middle
  for(int i=0;i<5;i++){
    float f=float(i),on=clamp(LAY-f,0.,1.);if(on<=0.)continue;
    float r0=i==0?.10:.235+.145*(f-1.)+.012,r1=.235+.145*f;r1=mix(r0,r1,on);
    if(r>r0&&r<r1){
      float n=i==0?6.:i==1?8.:i==2?12.:i==3?18.:40.,sp=SPIN*(i==0?1.:i==1?-.62:i==2?.4:i==3?-.27:.18);
      float k=(r-r0)/(r1-r0),w=.0052;
      float u1=r/w*.5+1.5*sin(n*(a+sp))+.0,u2=r/w*.5-1.5*sin(n*(a+sp)+1.2);
      float g=(px/w*.5)*(1.+n*3.*w*2./r);
      float t=.38+.2*sin(n*.5*(a+sp))+.1*sin(k*PI);
      float q=max(scr(u1,t,g),scr(u2,t*.72,g));
      vec3 cc=i==0?CRE:i==1?ICE:i==2?INK:i==3?YEL:CRE;
      c=mix(c,cc,q);al=max(al,q);
    }
    float e=ln(r-r1,.0016);c=mix(c,i==2?INK:CRE,e);al=max(al,e);
  }
  // spokes and grip
  float s=0.;for(int i=0;i<3;i++){vec2 q=rot(SPIN+float(i)*PI/1.5)*p;float y=(mod(atan(q.y,q.x)+PI,2.*PI)-PI);if(abs(y)<1.)s=max(s,step(r,.235)*step(.03,r)*ln(q.y,.007));}
  c=mix(c,INK,s);al=max(al,s);
  vec2 h=rot(SPIN)*p-vec2(.235,0.);float hd=length(h);float b=clamp((.052-hd)/px+.5,0.,1.);c=mix(c,CRE,b);al=max(al,b);
  float hr=b*scr(hd/.0115,.42,px/.0115);c=mix(c,INK,hr*.9);
  float hub=clamp((.034-r)/px+.5,0.,1.);c=mix(c,INK,hub);al=max(al,hub);
  return vec4(c,al);
}
vec2 toLL(vec2 q,float z,mat3 M){vec3 v=M*vec3(q.x,q.y,z);return vec2(atan(v.x,v.z),asin(clamp(v.y,-1.,1.)));}
vec3 tx(vec2 l){return texture2D(E,vec2(l.x/(2.*PI)+.5,.5-l.y/PI)).rgb;}
vec4 globe(vec2 p){
  float rad=ZOOM;vec2 q=p/rad;vec3 c=RED;float al=0.;float R1=.999;
  float cl=cos(LL.y),sl=sin(LL.y),co=cos(LL.x),so=sin(LL.x);
  mat3 X=mat3(1.,0.,0.,0.,cl,-sl,0.,sl,cl),Y=mat3(co,0.,-so,0.,1.,0.,so,0.,co);mat3 M=Y*X;
  float lim=dot(q,q);float e=ln((length(q)-1.)*rad,.002);
  // engraved lines, pushed up by the land under them
  float gap=.0118/rad;if(R.y<700.)gap*=1.25;
  float k0=floor(q.y/gap);
  if(lim<1.06){
    for(int i=-1;i<=8;i++){
      float yk=(k0-float(i))*gap;vec2 s=vec2(q.x,yk);float d=dot(s,s);if(d>.998)continue;
      vec2 l=toLL(s,sqrt(1.-d),M);vec3 t=tx(l);float land=smoothstep(.3,.7,t.b);
      float cs=2.*PI/180.;vec2 lq=(floor(l/cs)+.5)*cs;float lit=0.;for(int j=0;j<18;j++){if(REG[j].z<=0.)continue;float dl=abs(mod(lq.x-REG[j].x+PI,2.*PI)-PI)*cos(lq.y);float dd=length(vec2(dl,lq.y-REG[j].y));float w=(j<12?.235:.78)*REG[j].z;w*=.82+.36*h2(floor(l/cs)+float(j)*7.);lit=max(lit,step(dd,w));}
      float night=.5+.5*sin(l.x+HOUR);
      float hum=lit*land*.0012*sin(q.x*rad*150.+T*9.+l.y*30.);
      float top=yk+gap*land*(.2+5.6*smoothstep(.02,.75,t.r))+hum/rad;
      float wd=gap*(land>.5?mix(.235,.33,lit)*(1.-.35*smoothstep(.1,.6,t.r)):.035);
      // whatever's behind a hill is hidden by it
      float under=step(q.y,top)*step(yk-gap*.2,q.y)*land;c=mix(c,RED,under);al=mix(al,0.,under);
      float m=clamp((wd-abs(q.y-top))*rad/px+.5,0.,1.);
      float city=smoothstep(.04,.3,t.g);
      vec3 cc=mix(mix(INK,CRE,lit),YEL,city*lit*(.55+.45*night));
      if(land<.5)cc=mix(INK,CRE,lit*.0);
      float op=land>.5?1.:.55;c=mix(c,cc,m*op);al=max(al,m*op);
      if(city*lit>.25){float g=clamp((gap*1.15*city-abs(q.y-top))*rad/px+.5,0.,1.);c=mix(c,YEL,g);al=max(al,g);}
    }
  }
  c=mix(c,INK,e);al=max(al,e);
  // mirrors going up, late on
  return vec4(c,al);
}
vec4 sun(vec2 p){
  p*=.8;px*=.8;float r=length(p),a=atan(p.y,p.x);vec3 c=RED;float al=0.;float r0=.17;
  // light: lines straight out, cut off where the mirrors are
  float n=150.,u=a/(2.*PI)*n;float fl=.5+.5*ns(vec2(a*9.,r*3.-T*.25));
  float cover=SUNC;float shut=0.;
  for(int i=0;i<26;i++){
    float f=float(i),inc=h1(f+.3)*PI,tilt=.18+.75*h1(f+3.7),rr=.225+.0118*f;
    vec2 q=rot(inc+T*.006*(h1(f)-.5))*p;q.y/=tilt;float d=length(q);float aa=atan(q.y,q.x)/(2.*PI)+.5;
    float on=step(fract(aa*1.+T*.012*(1.+h1(f+9.))+h1(f+1.)),clamp(cover*16./(f*.35+1.)*.35+step(.02,cover)*.03+cover*cover,0.,1.));
    float thick=.0065*(.35+.9*h1(f+5.));float tick=step(.22,fract(aa*(60.+f*9.)+T*.05*(h1(f+2.)-.5)));
    float m=on*tick*clamp((thick-abs(d-rr)*mix(tilt,1.,abs(cos(aa*2.*PI))))/px+.5,0.,1.);
    float hide=step(r,r0)*step(0.,q.y); m*=1.-hide;
    vec3 cc=i-(i/5)*5==0?ICE:i-(i/3)*3==0?INK:CRE;c=mix(c,cc,m);al=max(al,m);
    shut=max(shut,0.);
  }
  float ray=scr(u,(.16+.42*fl)*smoothstep(1.25,.17,r)*(1.-cover*.93),px/max(r,.05)/(2.*PI)*n)*step(r0,r);
  float m2=ray*(1.-al);c=mix(c,YEL,m2);al=max(al,m2);
  float dsk=clamp((r0-r)/px+.5,0.,1.);
  float w=.0085;float yy=p.y+.012*sin(p.x*26.+T*.5)+.02*ns(p*9.+T*.1);float s=scr(yy/w,.42+.4*(1.-r/r0)+.25*ns(p*14.-T*.12),px/w);
  vec3 dc=mix(INK,YEL,s);c=mix(c,dc,dsk);al=max(al,dsk);
  // the gap we left for the Earth
  return vec4(c,al);
}
vec4 stars(vec2 p){
  vec2 q=rot(.5)*p*.86;q.y*=1.5;float r=length(q),a=atan(q.y,q.x);vec3 c=RED;float al=0.;
  float sw=a+4.2*log(r+.06)-T*.015;
  float arm=.5+.5*cos(2.*sw);arm=pow(arm,1.5);float dens=arm*smoothstep(1.15,.1,r)+smoothstep(.2,0.,r)*1.1;
  float gr=ns(q*26.+3.)*.55+ns(q*60.)*.45;dens*=.45+.9*gr;
  float w=.0118;float u=(r+.018*sin(a*2.+r*9.))/w-a/(2.*PI)*2.;float g=px*1.45/w;
  float reach=EXPL*1.25;float edge=reach+.05*ns(vec2(a*3.,T*.1))-.025;float got=smoothstep(edge+.004,edge-.004,r)*step(.0005,EXPL);
  float t=clamp(dens*1.15,.05,.92);
  // the traders: sectors that have gone over, ruled the other way
  float wa=(a+PI)/(2.*PI)*22.+T*.01,wr=r*9.;float cell=h2(vec2(mod(floor(wa),22.),floor(wr)))*.6+.4*h2(vec2(mod(floor(wa/2.),11.),floor(wr/2.)+30.));
  float tr=got*step(1.-cell,TRAD*1.15-.06)*step(.001,TRAD)*step(.17,r);
  float s=scr(u,t*mix(.8,1.25,got),g);
  vec3 cc=mix(INK,mix(CRE,YEL,smoothstep(.55,.9,dens)),got);
  c=mix(c,cc,s);al=s;
  if(tr>0.){float v=(q.x+q.y)/.0125;float s2=scr(v+T*.5,.7,px*1.9/.0125);c=mix(c,mix(RED,INK,s2),tr);al=mix(al,s2,tr);}
  float front=ln((r-edge)*1.,.0022)*step(.0005,EXPL)*step(EXPL,.985);c=mix(c,ICE,front);al=max(al,front);
  if(FIGHT>0.){float fr=ns(vec2(a*14.,r*22.)+T*2.);float z=smoothstep(.5,.62,fr)*smoothstep(.2,.0,abs(r-edge*.75))*FIGHT;float s3=scr((q.x*.7-q.y)/.006+T*5.,.5,px*1.8/.006);c=mix(c,PNK,z*s3);al=max(al,z*s3);}
  // turned into energy: the lines all go the same way
  if(ALL>0.){float y=p.y/.0125;float s4=scr(y,.06+.9*ALL*ALL,px/.0125);float m=smoothstep(0.,.35,ALL-.55*r);vec3 cn=mix(c,CRE,s4);c=mix(c,cn,m);al=mix(al,max(al*(1.-ALL),s4),m);}
  return vec4(c,al);
}
vec4 pick(int s,vec2 p){if(s==0)return wheel(p);if(s==1)return globe(p);if(s==2)return sun(p);return stars(p);}
void main(){
  RED=mix(vec3(.776,.071,.039),vec3(.64,0.,0.),HC);INK=vec3(.075,.008,.012);CRE=vec3(1.,.935,.83);YEL=vec3(1.,.765,.07);ICE=vec3(.60,.92,.94);PNK=vec3(1.,.62,.72);
  if(HC>.5){ICE=vec3(1.);PNK=vec3(1.);CRE=vec3(1.);INK=vec3(0.);}
  px=1./(C.z);vec2 p=(gl_FragCoord.xy-C.xy)/C.z;
  vec4 a=pick(SA,p*(1.+MIXT*.0));if(MIXT>0.){vec4 b=pick(SB,p);
    // one drawing wipes into the next along the lines
    float k=step(fract(p.y/.03),MIXT*1.02);a=mix(a,b,k);}
  vec3 bg=RED*(1.-.10*scr((gl_FragCoord.y+gl_FragCoord.x*.35)/ (R.y*.0075),.16,1./(R.y*.0075)));
  vec3 c=mix(bg,a.rgb,a.a);c=mix(c,vec3(.03,0.,.0),DARK*.94);c+=PULSE*.10*vec3(1.,.8,.6)*a.a;
  gl_FragColor=vec4(c,1.);
}`;
  function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) { console.error(gl.getShaderInfoLog(o)); return null; } return o; }
  var a = sh(gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'), b = sh(gl.FRAGMENT_SHADER, FS); if (!a || !b) return null;
  var P = gl.createProgram(); gl.attachShader(P, a); gl.attachShader(P, b); gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) { console.error(gl.getProgramInfoLog(P)); return null; } gl.useProgram(P);
  var q = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); var at = gl.getAttribLocation(P, 'p'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  var U = {}; 'R C T SPIN LAY MIXT HOUR ZOOM SUNC EXPL TRAD FIGHT ALL HC DARK PULSE LL SA SB REG E'.split(' ').forEach(function (n) { U[n] = gl.getUniformLocation(P, n); });
  var tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0]));
  var D = { ready: false, scale: 1, map: function (src) { var im = new Image(); im.onload = function () { gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im); ['WRAP_S', 'WRAP_T'].forEach(function (k) { gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_' + k], gl.CLAMP_TO_EDGE); }); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); D.ready = true; }; im.src = src; },
    draw: function (v) {
      var W = Math.round(innerWidth * D.scale), H = Math.round(innerHeight * D.scale); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; gl.viewport(0, 0, W, H); }
      gl.uniform2f(U.R, W, H); gl.uniform3f(U.C, v.cx * D.scale, H - v.cy * D.scale, v.r * D.scale); gl.uniform1i(U.SA, v.a); gl.uniform1i(U.SB, v.b); gl.uniform2f(U.LL, v.lon, v.lat); gl.uniform3fv(U.REG, v.reg); gl.uniform1f(U.HC, hc ? 1 : 0);
      for (var k in v.f) gl.uniform1f(U[k], v.f[k]); gl.drawArrays(gl.TRIANGLES, 0, 3);
    } };
  return D;
};
