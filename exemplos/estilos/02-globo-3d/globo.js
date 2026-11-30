// Globo 3D — Terra procedural + toda a água numa esfera + água doce. Three.js r170 local.
// Tudo é função do tempo t (hf-seek). Nada de requestAnimationFrame, relógio ou Math.random.
import * as THREE from "./lib/three.module.min.js";

const W = 1920, H = 1080, DUR = 12;
const R_AGUA = 1385 / 12742;   // 0,1087 do raio da Terra
const R_DOCE = 273 / 12742;    // 0,0214
const P = new THREE.Vector3(1.62, 0.12, 0.15);          // onde a água se junta
const SOL = new THREE.Vector3(-1.0, 0.28, 0.42).normalize();
const TILT = 0.41;
const rotTerra = (t) => -2.15 + 0.075 * t;
const rotNuvem = (t) => 0.04 * t;

// ---------- utilidades ----------
function mulberry32(a) { return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const sstep = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
const sstep5 = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * u * (u * (u * 6 - 15) + 10); };
const backOut = (u) => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2); };

// ---------- GLSL: ruído simplex 3D (Ashima/Stefan Gustavson, MIT) ----------
const NOISE = /* glsl */`
vec3 mod289(vec3 x){return x-floor(x*(1.0/289.0))*289.0;}
vec4 mod289(vec4 x){return x-floor(x*(1.0/289.0))*289.0;}
vec4 permute(vec4 x){return mod289(((x*34.0)+10.0)*x);}
vec4 taylorInvSqrt(vec4 r){return 1.79284291400159-0.85373472095314*r;}
float snoise(vec3 v){
  const vec2 C=vec2(1.0/6.0,1.0/3.0); const vec4 D=vec4(0.0,0.5,1.0,2.0);
  vec3 i=floor(v+dot(v,C.yyy)); vec3 x0=v-i+dot(i,C.xxx);
  vec3 g=step(x0.yzx,x0.xyz); vec3 l=1.0-g; vec3 i1=min(g.xyz,l.zxy); vec3 i2=max(g.xyz,l.zxy);
  vec3 x1=x0-i1+C.xxx; vec3 x2=x0-i2+C.yyy; vec3 x3=x0-D.yyy;
  i=mod289(i);
  vec4 p=permute(permute(permute(i.z+vec4(0.0,i1.z,i2.z,1.0))+i.y+vec4(0.0,i1.y,i2.y,1.0))+i.x+vec4(0.0,i1.x,i2.x,1.0));
  float n_=0.142857142857; vec3 ns=n_*D.wyz-D.xzx;
  vec4 j=p-49.0*floor(p*ns.z*ns.z); vec4 x_=floor(j*ns.z); vec4 y_=floor(j-7.0*x_);
  vec4 x=x_*ns.x+ns.yyyy; vec4 y=y_*ns.x+ns.yyyy; vec4 h=1.0-abs(x)-abs(y);
  vec4 b0=vec4(x.xy,y.xy); vec4 b1=vec4(x.zw,y.zw);
  vec4 s0=floor(b0)*2.0+1.0; vec4 s1=floor(b1)*2.0+1.0; vec4 sh=-step(h,vec4(0.0));
  vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy; vec4 a1=b1.xzyw+s1.xzyw*sh.zzww;
  vec3 p0=vec3(a0.xy,h.x); vec3 p1=vec3(a0.zw,h.y); vec3 p2=vec3(a1.xy,h.z); vec3 p3=vec3(a1.zw,h.w);
  vec4 norm=taylorInvSqrt(vec4(dot(p0,p0),dot(p1,p1),dot(p2,p2),dot(p3,p3)));
  p0*=norm.x; p1*=norm.y; p2*=norm.z; p3*=norm.w;
  vec4 m=max(0.5-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.0); m=m*m;
  return 105.0*dot(m*m,vec4(dot(p0,x0),dot(p1,x1),dot(p2,x2),dot(p3,x3)));
}
float fbm(vec3 p, int oct){ float f=0.0, a=0.5; for(int i=0;i<9;i++){ if(i>=oct) break; f+=a*snoise(p); p=p*2.03+vec3(1.7,3.1,5.3); a*=0.5; } return f; }
float ridged(vec3 p){ float f=0.0, a=0.5; for(int i=0;i<5;i++){ float n=1.0-abs(snoise(p)); f+=a*n*n; p=p*2.1+vec3(4.2); a*=0.5; } return f; }
`;

// ---------- assar texturas (uma vez, na GPU) ----------
const BAKE_FRAG = /* glsl */`
precision highp float;
uniform int uModo; varying vec2 vUv;
${NOISE}
vec3 dirDe(vec2 uv){ float phi=uv.x*6.28318530718; float th=(1.0-uv.y)*3.14159265359;
  return vec3(-cos(phi)*sin(th), cos(th), sin(phi)*sin(th)); }
float alturaBruta(vec3 p){
  vec3 w=vec3(snoise(p*1.3+vec3(1.7,9.2,3.1)), snoise(p*1.3+vec3(8.3,2.8,5.6)), snoise(p*1.3+vec3(4.1,6.3,7.9)));
  vec3 q=p+0.30*w;
  float c=fbm(q*1.15+vec3(SEMENTE), 8);
  float r=ridged(q*2.6+vec3(7.7));
  return c + 0.16*r*smoothstep(0.02,0.30,c) + 0.07;
}
float altura(vec3 p){ return clamp(0.5+(alturaBruta(p)-0.1)*1.15, 0.0, 1.0); }
void main(){
  vec3 p=dirDe(vUv);
  float lat=asin(clamp(p.y,-1.0,1.0)); float alat=abs(lat);
  if(uModo==0){
    float h=altura(p);
    float det=snoise(p*48.0)*0.5+0.5; float det2=snoise(p*160.0)*0.5+0.5;
    vec3 col;
    if(h>=0.5){
      float alt=(h-0.5)*2.0;
      float m=fbm(p*2.2+vec3(11.0),5)*0.5+0.5;
      float seco=(1.0-m)+0.5*exp(-pow((alat-0.40)/0.17,2.0))-0.40*exp(-pow(alat/0.22,2.0));
      vec3 floresta=vec3(0.10,0.22,0.07), campo=vec3(0.34,0.38,0.17), deserto=vec3(0.80,0.63,0.40);
      vec3 rocha=vec3(0.44,0.37,0.30), tundra=vec3(0.52,0.50,0.43), neve=vec3(0.96,0.97,0.98);
      col=mix(floresta,campo,smoothstep(0.35,0.75,1.0-m));
      col=mix(col,deserto,smoothstep(0.78,1.02,seco+0.12*(det-0.5)));
      col=mix(col,tundra,smoothstep(0.95,1.15,alat));
      col=mix(col,rocha,smoothstep(0.30,0.60,alt+0.1*(det-0.5)));
      col=mix(col,neve,smoothstep(0.80,0.92,alt+0.45*smoothstep(0.95,1.25,alat)));
      col*=0.80+0.30*det*det2+0.12*det;
    } else {
      float prof=0.5-h;
      col=mix(vec3(0.60,0.54,0.45), vec3(0.36,0.33,0.32), smoothstep(0.02,0.25,prof));
      float sal=smoothstep(0.30,0.48,prof)*smoothstep(0.35,0.7,fbm(p*6.0+vec3(3.0),4)*0.5+0.5);
      col=mix(col, vec3(0.86,0.84,0.79), sal);
      col*=0.82+0.30*det*det2;
    }
    gl_FragColor=vec4(col,h);
  } else if(uModo==1){
    vec3 q=p*1.6; vec3 w=vec3(fbm(q+vec3(2.0),4),fbm(q+vec3(7.0),4),fbm(q+vec3(13.0),4));
    float d=fbm(p*2.6+1.3*w+vec3(31.0),7)*0.5+0.5;
    d+=0.10*cos(lat*7.0)+0.06*exp(-pow(lat/0.12,2.0));
    float nuvem=smoothstep(0.50,0.78,d)*(0.75+0.25*(snoise(p*30.0)*0.5+0.5));
    float gelo=smoothstep(1.16,1.26,alat+0.07*snoise(p*7.0));
    float h=altura(p);
    float terra=step(0.5,h);
    float n=snoise(p*120.0)*0.5+0.5; float n2=snoise(p*300.0)*0.5+0.5;
    float aglomera=smoothstep(0.30,0.60,fbm(p*5.0+vec3(17.0),4)*0.5+0.5-0.12);
    float cidade=0.7*smoothstep(0.80,1.05,n*0.6+n2*0.5)*aglomera*terra*(1.0-gelo)*(1.0-smoothstep(0.9,1.1,alat))*smoothstep(0.501,0.52,h);
    gl_FragColor=vec4(nuvem,gelo,cidade,1.0);
  } else {
    vec3 eixo=normalize(vec3(0.35,1.0,0.25));
    float banda=exp(-pow(dot(p,eixo)/0.22,2.0));
    float n=fbm(p*3.0+vec3(5.0),6)*0.5+0.5; float n2=fbm(p*9.0,4)*0.5+0.5;
    vec3 c=banda*(0.3+n)*mix(vec3(0.010,0.012,0.026), vec3(0.022,0.014,0.030), n2);
    c+=vec3(0.0015,0.002,0.004)*(n);
    c*=smoothstep(0.25,0.75,n2*0.6+n*0.6);
    gl_FragColor=vec4(c,1.0);
  }
}`;

const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: "high-performance" });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0x000000, 1);

function assar(modo, w, h, tipo) {
  const rt = new THREE.WebGLRenderTarget(w, h, { type: tipo, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter,
    generateMipmaps: true, wrapS: THREE.RepeatWrapping, wrapT: THREE.ClampToEdgeWrapping, depthBuffer: false });
  const mat = new THREE.ShaderMaterial({ uniforms: { uModo: { value: modo } }, defines: { SEMENTE: "4.37" },
    vertexShader: "varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.0,1.0); }",
    fragmentShader: BAKE_FRAG, depthTest: false, depthWrite: false });
  const cena = new THREE.Scene(); const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat); cena.add(quad);
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping;
  renderer.setRenderTarget(rt); renderer.render(cena, cam); renderer.setRenderTarget(null);
  renderer.toneMapping = tm;
  mat.dispose(); quad.geometry.dispose();
  rt.texture.anisotropy = 8;
  return rt;
}

// ---------- cena ----------
const cena = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, W / H, 0.01, 300);
const uT = { value: 0 };

let rtMapa, rtAux, rtCeu, mapaCPU;
const grupoTilt = new THREE.Group(); grupoTilt.rotation.z = TILT; cena.add(grupoTilt);
let terra, nuvens, halo, aguaEsfera, aguaBorda, doce, doceBrilho, particulas, estrelas, ceu;
const U = {}; // uniforms compartilhados

function montar() {
  rtMapa = assar(0, 2048, 1024, THREE.HalfFloatType);
  rtAux = assar(1, 2048, 1024, THREE.UnsignedByteType);
  rtCeu = assar(2, 2048, 1024, THREE.UnsignedByteType);
  const rtPeq = assar(0, 256, 128, THREE.UnsignedByteType);
  mapaCPU = new Uint8Array(256 * 128 * 4);
  renderer.readRenderTargetPixels(rtPeq, 0, 0, 256, 128, mapaCPU);

  Object.assign(U, {
    uMap: { value: rtMapa.texture }, uAux: { value: rtAux.texture }, uSol: { value: SOL.clone() },
    uMar: { value: 0.5 }, uGelo: { value: 1 }, uNuvemOff: { value: 0 }, uNuvemOp: { value: 1 }, uT,
    uTex: { value: new THREE.Vector2(1 / 2048, 1 / 1024) },
  });

  // Terra
  const vTerra = /* glsl */`
    varying vec2 vUv; varying vec3 vNw; varying vec3 vLeste; varying vec3 vNorte; varying vec3 vPw;
    void main(){ vUv=uv; float phi=uv.x*6.28318530718; float th=(1.0-uv.y)*3.14159265359;
      mat3 m=mat3(modelMatrix);
      vNw=normalize(m*normal); vLeste=normalize(m*vec3(sin(phi),0.0,cos(phi)));
      vNorte=normalize(m*vec3(cos(phi)*cos(th), sin(th), -sin(phi)*cos(th)));
      vec4 wp=modelMatrix*vec4(position,1.0); vPw=wp.xyz; gl_Position=projectionMatrix*viewMatrix*wp; }`;
  const fTerra = /* glsl */`
    uniform sampler2D uMap; uniform sampler2D uAux; uniform vec3 uSol; uniform float uMar; uniform float uGelo;
    uniform float uNuvemOff; uniform float uNuvemOp; uniform float uT; uniform vec2 uTex;
    varying vec2 vUv; varying vec3 vNw; varying vec3 vLeste; varying vec3 vNorte; varying vec3 vPw;
    void main(){
      vec4 T=texture2D(uMap,vUv); float h=T.a;
      float hL=texture2D(uMap,vUv+vec2(uTex.x,0.0)).a; float hN=texture2D(uMap,clamp(vUv+vec2(0.0,uTex.y),0.0,1.0)).a;
      vec3 Ng=normalize(vNw); vec3 V=normalize(cameraPosition-vPw);
      float terra=smoothstep(uMar-0.004,uMar+0.004,h);
      vec3 Nl=normalize(Ng-7.0*((hL-h)*vLeste+(hN-h)*vNorte));
      vec3 Nw=normalize(Ng+0.012*(vLeste*sin(vUv.x*2300.0+uT*1.6+sin(vUv.y*700.0))+vNorte*cos(vUv.y*1700.0-uT*1.3+sin(vUv.x*900.0))));
      float prof=max(uMar-h,0.0);
      vec3 raso=vec3(0.020,0.20,0.30), fundo=vec3(0.004,0.028,0.11);
      vec3 oceano=mix(raso,fundo,smoothstep(0.0,0.09,prof));
      vec3 alb=pow(T.rgb,vec3(2.2));
      float eraMar=1.0-step(0.5,h);
      float molhado=eraMar*terra*exp(-max(h-uMar,0.0)*35.0);
      alb*=1.0-0.5*molhado;
      vec3 N=normalize(mix(Ng,Nl,terra));
      vec3 col=mix(oceano,alb,terra);
      vec4 A=texture2D(uAux,vUv); float gelo=A.g*uGelo; col=mix(col,vec3(0.80,0.86,0.95),gelo);
      float sombraNuvem=texture2D(uAux,vec2(vUv.x-uNuvemOff,vUv.y)).r*uNuvemOp;
      float ndl=dot(N,uSol); float ndlG=dot(Ng,uSol);
      float dif=max(ndl,0.0)*0.85+0.15*max(ndlG,0.0);
      vec3 luz=col*dif*2.6*(1.0-0.6*sombraNuvem);
      float agua=(1.0-terra)*(1.0-gelo);
      vec3 Hh=normalize(uSol+V); float nh=max(dot(Nw,Hh),0.0);
      float fres=0.04+0.96*pow(clamp(1.0-max(dot(Ng,V),0.0),0.0,1.0),5.0);
      luz+=vec3(1.0,0.90,0.75)*(pow(nh,420.0)*2.2+pow(nh,40.0)*0.05)*agua*smoothstep(0.0,0.2,ndlG)*(1.0-0.8*sombraNuvem);
      luz+=vec3(0.10,0.18,0.30)*fres*agua*smoothstep(-0.1,0.4,ndlG)*0.6;
      float noite=1.0-smoothstep(-0.18,0.06,ndlG);
      luz+=vec3(1.0,0.60,0.25)*A.b*noite*1.1*(1.0-0.85*sombraNuvem);
      float borda=pow(clamp(1.0-max(dot(Ng,V),0.0),0.0,1.0),2.6);
      luz+=vec3(0.22,0.48,1.0)*borda*smoothstep(-0.30,0.55,ndlG)*1.3;
      luz+=vec3(0.004,0.010,0.025)*smoothstep(-0.2,0.6,ndlG);
      gl_FragColor=vec4(luz,1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`;
  terra = new THREE.Mesh(new THREE.SphereGeometry(1, 256, 128), new THREE.ShaderMaterial({ uniforms: U, vertexShader: vTerra, fragmentShader: fTerra }));
  grupoTilt.add(terra);

  // Nuvens
  const vSimples = /* glsl */`varying vec2 vUv; varying vec3 vNw; varying vec3 vPw;
    void main(){ vUv=uv; vNw=normalize(mat3(modelMatrix)*normal); vec4 wp=modelMatrix*vec4(position,1.0); vPw=wp.xyz;
      gl_Position=projectionMatrix*viewMatrix*wp; }`;
  nuvens = new THREE.Mesh(new THREE.SphereGeometry(1.009, 192, 96), new THREE.ShaderMaterial({
    uniforms: U, vertexShader: vSimples, transparent: true, depthWrite: false,
    fragmentShader: /* glsl */`uniform sampler2D uAux; uniform vec3 uSol; uniform float uNuvemOp;
      varying vec2 vUv; varying vec3 vNw; varying vec3 vPw;
      void main(){ float d=texture2D(uAux,vUv).r*uNuvemOp; vec3 N=normalize(vNw); float ndl=dot(N,uSol);
        vec3 c=vec3(1.0)*(0.015+1.9*max(ndl,0.0))+vec3(1.0,0.45,0.2)*0.35*exp(-pow(ndl/0.12,2.0));
        float a=d*(0.30+0.70*smoothstep(-0.2,0.3,ndl));
        gl_FragColor=vec4(c,a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` }));
  grupoTilt.add(nuvens);

  // Halo da atmosfera
  halo = new THREE.Mesh(new THREE.SphereGeometry(1.075, 128, 64), new THREE.ShaderMaterial({
    uniforms: U, side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: /* glsl */`varying vec3 vN; varying vec3 vV; varying vec3 vNw;
      void main(){ vN=normalize(normalMatrix*normal); vec4 mv=modelViewMatrix*vec4(position,1.0); vV=normalize(-mv.xyz);
        vNw=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*mv; }`,
    fragmentShader: /* glsl */`uniform vec3 uSol; varying vec3 vN; varying vec3 vV; varying vec3 vNw;
      void main(){ float k=-dot(normalize(vN),normalize(vV)); float g=smoothstep(0.0,0.37,k); g=pow(g,2.4);
        float s=smoothstep(-0.45,0.55,dot(normalize(vNw),uSol));
        vec3 c=vec3(0.28,0.56,1.0)*g*(0.08+1.7*s);
        gl_FragColor=vec4(c,1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` }));
  cena.add(halo);

  // Céu: nebulosa assada + estrelas
  ceu = new THREE.Mesh(new THREE.SphereGeometry(150, 64, 32), new THREE.MeshBasicMaterial({ map: rtCeu.texture, side: THREE.BackSide, depthWrite: false, toneMapped: false }));
  cena.add(ceu);
  {
    const rnd = mulberry32(77); const N = 3200;
    const pos = new Float32Array(N * 3), tam = new Float32Array(N), fase = new Float32Array(N), cor = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) {
      const u = rnd() * 2 - 1, a = rnd() * Math.PI * 2, s = Math.sqrt(1 - u * u);
      pos.set([140 * s * Math.cos(a), 140 * u, 140 * s * Math.sin(a)], i * 3);
      const b = Math.pow(rnd(), 3.2);
      tam[i] = 1.2 + 3.4 * b; fase[i] = rnd() * 6.283;
      const k = rnd(); const c = k < 0.2 ? [1.0, 0.82, 0.62] : k < 0.55 ? [0.75, 0.85, 1.0] : [1, 1, 1];
      const br = 0.35 + 0.9 * b; cor.set([c[0] * br, c[1] * br, c[2] * br], i * 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("aTam", new THREE.BufferAttribute(tam, 1));
    g.setAttribute("aFase", new THREE.BufferAttribute(fase, 1)); g.setAttribute("aCor", new THREE.BufferAttribute(cor, 3));
    estrelas = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: { uT }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: /* glsl */`uniform float uT; attribute float aTam; attribute float aFase; attribute vec3 aCor; varying vec3 vC;
        void main(){ float tw=0.72+0.28*sin(uT*(1.3+fract(aFase)*2.2)+aFase*7.0); vC=aCor*tw;
          vec4 mv=modelViewMatrix*vec4(position,1.0); gl_PointSize=aTam; gl_Position=projectionMatrix*mv; }`,
      fragmentShader: /* glsl */`varying vec3 vC; void main(){ vec2 d=gl_PointCoord-0.5; float r=length(d);
        float a=smoothstep(0.5,0.0,r); gl_FragColor=vec4(vC*a*a,1.0); }` }));
    cena.add(estrelas);
  }

  // Ambiente (reflexos da esfera de água): céu escuro, sol e a Terra azul ao lado
  {
    const envCena = new THREE.Scene();
    const dirTerra = P.clone().multiplyScalar(-1).normalize();
    envCena.add(new THREE.Mesh(new THREE.SphereGeometry(10, 64, 32), new THREE.ShaderMaterial({
      side: THREE.BackSide, uniforms: { uSol: { value: SOL }, uTerra: { value: dirTerra } },
      vertexShader: "varying vec3 vD; void main(){ vD=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }",
      fragmentShader: /* glsl */`uniform vec3 uSol; uniform vec3 uTerra; varying vec3 vD;
        void main(){ vec3 d=normalize(vD); float s=max(dot(d,uSol),0.0);
          vec3 c=vec3(0.004,0.005,0.010)+vec3(1.0,0.95,0.85)*(pow(s,900.0)*60.0+pow(s,30.0)*0.6);
          float e=dot(d,uTerra); c+=vec3(0.06,0.20,0.45)*smoothstep(0.76,0.80,e)*(0.3+0.7*max(dot(d,uSol)+0.6,0.0));
          c+=vec3(0.03,0.05,0.10)*max(d.y,0.0);
          gl_FragColor=vec4(c,1.0); }` })));
    const pm = new THREE.PMREMGenerator(renderer);
    const env = pm.fromScene(envCena, 0, 0.1, 100);
    cena.environment = env.texture;
    pm.dispose();
  }
  cena.environmentIntensity = 1.0;
  const sol = new THREE.DirectionalLight(0xfff1df, 3.2); sol.position.copy(SOL).multiplyScalar(20); cena.add(sol);
  cena.add(new THREE.AmbientLight(0x1b2a44, 0.25));

  // Esfera com toda a água: vidro líquido (transmissão + refração + dispersão) que ondula
  const ond = { value: 0 };
  const matAgua = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 0, roughness: 0.035, transmission: 1, thickness: 0.45, ior: 1.333,
    attenuationColor: new THREE.Color(0.10, 0.40, 0.95), attenuationDistance: 0.12, emissive: new THREE.Color(0.02, 0.10, 0.26), emissiveIntensity: 0.35, specularIntensity: 1, envMapIntensity: 1.1,
    dispersion: 0.35, clearcoat: 0.6, clearcoatRoughness: 0.05 });
  matAgua.onBeforeCompile = (sh) => {
    sh.uniforms.uT = uT; sh.uniforms.uOnda = ond;
    const f = /* glsl */`uniform float uT; uniform float uOnda;
      float onda(vec3 p){ return sin(p.x*5.5+uT*2.3)*sin(p.y*4.7+uT*1.7+1.3)*sin(p.z*5.1+uT*2.9+0.4)
        + 0.5*sin(p.x*11.0-uT*3.1+p.z*7.0)*sin(p.y*9.0+uT*2.2); }
      vec3 gradOnda(vec3 p){ float e=0.01; float f0=onda(p); return vec3(onda(p+vec3(e,0,0))-f0, onda(p+vec3(0,e,0))-f0, onda(p+vec3(0,0,e))-f0)/e; }
    `;
    sh.vertexShader = f + sh.vertexShader
      .replace("#include <beginnormal_vertex>", `#include <beginnormal_vertex>
        { vec3 gg=gradOnda(position); objectNormal=normalize(objectNormal-uOnda*(gg-dot(gg,objectNormal)*objectNormal)); }`)
      .replace("#include <begin_vertex>", `#include <begin_vertex>
        transformed+=normal*onda(position)*uOnda;`);
  };
  aguaEsfera = new THREE.Mesh(new THREE.SphereGeometry(1, 160, 96), matAgua);
  aguaEsfera.userData.onda = ond;
  cena.add(aguaEsfera);
  aguaBorda = new THREE.Mesh(new THREE.SphereGeometry(1.06, 96, 48), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uSol: U.uSol, uForca: { value: 1 } },
    vertexShader: /* glsl */`varying vec3 vN; varying vec3 vV; varying vec3 vNw; void main(){ vN=normalize(normalMatrix*normal);
      vec4 mv=modelViewMatrix*vec4(position,1.0); vV=normalize(-mv.xyz); vNw=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*mv; }`,
    fragmentShader: /* glsl */`uniform vec3 uSol; uniform float uForca; varying vec3 vN; varying vec3 vV; varying vec3 vNw;
      void main(){ float f=pow(clamp(1.0-max(dot(normalize(vN),normalize(vV)),0.0),0.0,1.0),3.0); float s=0.35+0.65*smoothstep(-0.5,0.6,dot(normalize(vNw),uSol));
        gl_FragColor=vec4(vec3(0.30,0.62,1.0)*f*s*0.9*uForca,1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` }));
  cena.add(aguaBorda);

  // Água doce: bolinha brilhante no centro
  doce = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 32), new THREE.ShaderMaterial({
    uniforms: { uSol: U.uSol, uT },
    vertexShader: vSimples,
    fragmentShader: /* glsl */`uniform vec3 uSol; uniform float uT; varying vec3 vNw; varying vec3 vPw; varying vec2 vUv;
      void main(){ vec3 N=normalize(vNw); vec3 V=normalize(cameraPosition-vPw); float f=pow(clamp(1.0-max(dot(N,V),0.0),0.0,1.0),2.0);
        float l=0.45+0.9*max(dot(N,uSol),0.0);
        vec3 c=mix(vec3(0.05,0.75,0.62),vec3(0.55,1.0,0.95),f)*l*0.85 + vec3(0.05,0.35,0.32)*0.5;
        float H=pow(max(dot(N,normalize(uSol+V)),0.0),60.0); c+=vec3(1.0)*H*2.0;
        gl_FragColor=vec4(c,1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` }));
  cena.add(doce);
  {
    const cv = document.createElement("canvas"); cv.width = cv.height = 256; const g = cv.getContext("2d");
    const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    gr.addColorStop(0, "rgba(200,255,245,1)"); gr.addColorStop(0.18, "rgba(120,240,220,0.55)");
    gr.addColorStop(0.5, "rgba(60,200,200,0.12)"); gr.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
    doceBrilho = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx, blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false, transparent: true }));
    doceBrilho.renderOrder = 10; cena.add(doceBrilho);
  }

  // Partículas: a água sai dos oceanos e voa até a esfera
  {
    const rnd = mulberry32(2026); const N = 14000;
    const ini = new Float32Array(N * 3), fim = new Float32Array(N * 3), curva = new Float32Array(N * 3);
    const dep = new Float32Array(N), dur = new Float32Array(N), tam = new Float32Array(N);
    let i = 0, guarda = 0;
    while (i < N && guarda < N * 40) {
      guarda++;
      const u = rnd() * 2 - 1, a = rnd() * Math.PI * 2, s = Math.sqrt(1 - u * u);
      const x = s * Math.cos(a), y = u, z = s * Math.sin(a);
      // uv da SphereGeometry: x=-cos(phi) sin(th), y=cos(th), z=sin(phi) sin(th)
      const th = Math.acos(y); let phi = Math.atan2(z, -x); if (phi < 0) phi += Math.PI * 2;
      const uu = phi / (Math.PI * 2), vv = 1 - th / Math.PI;
      const px = Math.min(255, Math.floor(uu * 256)), py = Math.min(127, Math.floor(vv * 128));
      const h = mapaCPU[(py * 256 + px) * 4 + 3] / 255;
      if (h >= 0.49) continue;
      ini.set([x, y, z], i * 3);
      let ex, ey, ez; do { ex = rnd() * 2 - 1; ey = rnd() * 2 - 1; ez = rnd() * 2 - 1; } while (ex * ex + ey * ey + ez * ez > 1);
      fim.set([ex, ey, ez], i * 3);
      curva.set([(rnd() - 0.5) * 0.6, (rnd() - 0.3) * 0.7, (rnd() - 0.5) * 0.6], i * 3);
      dep[i] = 3.0 + 2.1 * Math.pow(rnd(), 0.85);
      dur[i] = 0.85 + 0.55 * rnd();
      tam[i] = 0.006 + 0.016 * Math.pow(rnd(), 2);
      i++;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(ini, 3)); g.setAttribute("aFim", new THREE.BufferAttribute(fim, 3));
    g.setAttribute("aCurva", new THREE.BufferAttribute(curva, 3)); g.setAttribute("aDep", new THREE.BufferAttribute(dep, 1));
    g.setAttribute("aDur", new THREE.BufferAttribute(dur, 1)); g.setAttribute("aTam", new THREE.BufferAttribute(tam, 1));
    g.setDrawRange(0, i);
    particulas = new THREE.Points(g, new THREE.ShaderMaterial({
      uniforms: { uT, uRot0: { value: rotTerra(0) }, uRotW: { value: 0.075 }, uTilt: { value: TILT }, uP: { value: P }, uRw: { value: R_AGUA },
        uEsc: { value: H / (2 * Math.tan(THREE.MathUtils.degToRad(17.5))) } },
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: /* glsl */`uniform float uT; uniform float uRot0; uniform float uRotW; uniform float uTilt; uniform vec3 uP; uniform float uRw; uniform float uEsc;
        attribute vec3 aFim; attribute vec3 aCurva; attribute float aDep; attribute float aDur; attribute float aTam; varying float vA; varying float vQ;
        void main(){
          float p=clamp((uT-aDep)/aDur,0.0,1.0);
          if(p<=0.0||p>=1.0){ gl_Position=vec4(3.0,3.0,3.0,1.0); gl_PointSize=0.0; vA=0.0; return; }
          float an=uRot0+uRotW*aDep; vec3 s=position;
          s=vec3(s.x*cos(an)+s.z*sin(an), s.y, -s.x*sin(an)+s.z*cos(an));
          s=vec3(s.x*cos(uTilt)-s.y*sin(uTilt), s.x*sin(uTilt)+s.y*cos(uTilt), s.z);
          vec3 p0=s*1.012; vec3 p2=uP+aFim*uRw*0.75; vec3 p1=s*1.55+(p2-s)*0.32+aCurva;
          float e=p*p*(3.0-2.0*p);
          vec3 pos=mix(mix(p0,p1,e),mix(p1,p2,e),e);
          vA=smoothstep(0.0,0.10,p)*(1.0-smoothstep(0.80,1.0,p)); vQ=p;
          vec4 mv=viewMatrix*vec4(pos,1.0);
          gl_PointSize=max(1.5, aTam*uEsc/(-mv.z)*(1.0-0.5*e));
          gl_Position=projectionMatrix*mv; }`,
      fragmentShader: /* glsl */`varying float vA; varying float vQ; void main(){ vec2 d=gl_PointCoord-0.5; float r=length(d);
        float a=smoothstep(0.5,0.05,r)*vA; vec3 c=mix(vec3(0.55,0.85,1.0),vec3(0.25,0.55,1.0),vQ)*1.4;
        gl_FragColor=vec4(c*a,1.0); }` }));
    particulas.frustumCulled = false;
    cena.add(particulas);
  }
}

// ---------- câmera: chaves no tempo, spline de Hermite (log da distância) ----------
function alvoComDesvio(base, az, desvio) { // desvia o alvo para a direita da câmera: o objeto fica à esquerda do quadro
  return [base.x + Math.cos(az) * desvio, base.y, base.z - Math.sin(az) * desvio];
}
const CH = [
  { t: 0.0,  alvo: [0, 0, 0],        d: 4.55, az: -0.30, el: 0.14 },
  { t: 2.9,  alvo: [0.03, 0.0, 0],   d: 3.95, az: -0.10, el: 0.10 },
  { t: 4.6,  alvo: [0.55, 0.05, 0],  d: 5.50, az: 0.06, el: 0.13 },
  { t: 6.1,  alvo: [0.86, 0.08, 0],  d: 6.20, az: 0.16, el: 0.15 },
  { t: 7.5,  alvo: alvoComDesvio(P, 0.40, 0.070), d: 0.80, az: 0.40, el: 0.09 },
  { t: 9.25, alvo: alvoComDesvio(P, 0.58, 0.060), d: 0.70, az: 0.58, el: 0.05 },
  { t: 10.7, alvo: [0.95, -0.50, 0],  d: 6.00, az: 0.30, el: 0.16 },
  { t: 12.0, alvo: [0.95, -0.55, 0],  d: 6.40, az: 0.20, el: 0.18 },
];
function hermite(chaves, t, pega) {
  const n = chaves.length;
  if (t <= chaves[0].t) return pega(chaves[0]);
  if (t >= chaves[n - 1].t) return pega(chaves[n - 1]);
  let i = 0; while (t > chaves[i + 1].t) i++;
  const k0 = chaves[Math.max(0, i - 1)], k1 = chaves[i], k2 = chaves[i + 1], k3 = chaves[Math.min(n - 1, i + 2)];
  const h = k2.t - k1.t, u = (t - k1.t) / h;
  const v1 = pega(k1), v2 = pega(k2), v0 = pega(k0), v3 = pega(k3);
  const m1 = (v2 - v0) / Math.max(1e-6, k2.t - k0.t) * h * (i === 0 ? 0.6 : 1);
  const m2 = (v3 - v1) / Math.max(1e-6, k3.t - k1.t) * h * (i + 2 >= n ? 0.6 : 1);
  const u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * v1 + (u3 - 2 * u2 + u) * m1 + (-2 * u3 + 3 * u2) * v2 + (u3 - u2) * m2;
}
const alvo = new THREE.Vector3();
function poeCamera(t) {
  alvo.set(hermite(CH, t, (k) => k.alvo[0]), hermite(CH, t, (k) => k.alvo[1]), hermite(CH, t, (k) => k.alvo[2]));
  const d = Math.exp(hermite(CH, t, (k) => Math.log(k.d)));
  const az = hermite(CH, t, (k) => k.az), el = hermite(CH, t, (k) => k.el);
  camera.position.set(alvo.x + d * Math.sin(az) * Math.cos(el), alvo.y + d * Math.sin(el), alvo.z + d * Math.cos(az) * Math.cos(el));
  camera.lookAt(alvo);
  camera.updateMatrixWorld();
}

// ---------- rótulos HTML presos aos objetos ----------
const tmp = new THREE.Vector3(), dir = new THREE.Vector3();
function tela(v) { tmp.copy(v).project(camera); return [(tmp.x * 0.5 + 0.5) * W, (-tmp.y * 0.5 + 0.5) * H]; }
function raioTela(c, r) { dir.setFromMatrixColumn(camera.matrixWorld, 0).multiplyScalar(r).add(c); const a = tela(c), b = tela(dir); return Math.hypot(b[0] - a[0], b[1] - a[1]); }
const ancTerra = document.getElementById("anc-terra"), ancAgua = document.getElementById("anc-agua"), ancDoce = document.getElementById("anc-doce");
const zero = new THREE.Vector3();
function poeRotulos(raioAgua) {
  const [cx, cy] = tela(zero), r = raioTela(zero, 1);
  ancTerra.style.transform = `translate(${(cx - 0.86 * r).toFixed(1)}px, ${(cy - 0.50 * r).toFixed(1)}px)`;
  const [ax, ay] = tela(P), ra = raioTela(P, Math.max(raioAgua, 1e-4) * 1.04);
  ancAgua.style.transform = `translate(${(ax + ra).toFixed(1)}px, ${ay.toFixed(1)}px)`;
  ancDoce.style.transform = `translate(${ax.toFixed(1)}px, ${ay.toFixed(1)}px)`;
}

// ---------- quadro em t ----------
function desenha(t) {
  t = clamp(t, 0, DUR);
  uT.value = t;
  terra.rotation.y = rotTerra(t);
  nuvens.rotation.y = rotTerra(t) + rotNuvem(t);
  U.uNuvemOff.value = rotNuvem(t) / (Math.PI * 2);
  const seca = sstep5(3.0, 5.8, t);
  U.uMar.value = 0.5 - 0.56 * seca;
  U.uGelo.value = 1 - sstep(3.0, 4.9, t);
  U.uNuvemOp.value = 1 - 0.78 * sstep(3.0, 5.6, t);
  halo.material.uniformsNeedUpdate = true;

  const cheio = sstep(3.85, 6.35, t);
  const ra = R_AGUA * Math.cbrt(cheio);
  const chegando = sstep(3.8, 4.6, t) * (1 - sstep(6.2, 7.4, t));
  aguaEsfera.visible = aguaBorda.visible = ra > 1e-3;
  aguaEsfera.position.copy(P); aguaEsfera.scale.setScalar(Math.max(ra, 1e-4));
  aguaEsfera.userData.onda.value = 0.012 + 0.05 * chegando;
  aguaBorda.position.copy(P); aguaBorda.scale.setScalar(Math.max(ra, 1e-4));
  aguaBorda.material.uniforms.uForca.value = 0.6 + 0.4 * cheio;

  const ud = clamp((t - 6.95) / 0.65, 0, 1);
  const rd = R_DOCE * (ud > 0 ? backOut(ud) : 0);
  doce.visible = rd > 1e-5; doce.position.copy(P); doce.scale.setScalar(Math.max(rd, 1e-5));
  const pulso = 1 + 0.12 * Math.sin(t * 5.0);
  doceBrilho.visible = doce.visible; doceBrilho.position.copy(P);
  doceBrilho.scale.setScalar(Math.max(rd, 1e-5) * 5.0 * pulso);
  doceBrilho.material.opacity = 0.55 * sstep(6.95, 7.5, t) * (1 - 0.5 * sstep(9.4, 10.6, t));

  estrelas.rotation.y = t * 0.004;
  poeCamera(t);
  halo.position.set(0, 0, 0);
  poeRotulos(ra);
  renderer.render(cena, camera);
}

// ---------- preparação + protocolo de seek ----------
async function preparar() {
  montar();
  desenha(7.8);
  await renderer.compileAsync(cena, camera);
  desenha(0);
  const px = new Uint8Array(4);
  const gl = renderer.getContext(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  window.addEventListener("hf-seek", (e) => desenha(e.detail.time));
  window.__globo = { desenha };
}
preparar().then(() => window.__globoPronto && window.__globoPronto(), (err) => { console.error("globo falhou", err); window.__globoPronto && window.__globoPronto(); });
