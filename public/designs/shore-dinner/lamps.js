/* ============================================================
   LAMPS: a photograph whose lights can be turned up and down
   ------------------------------------------------------------
   Each picture was taken with one light at a time (the sky alone, these candles alone, that
   lantern alone). Light adds up, so adding the pictures gives the scene with any of them lit,
   dimmed or flickering, and the shadows are always right.
     var L = Lamps(canvas, { ratio, expo: {pass: stops}, flames: [[x, y, height, pass]], sea: [top, foot], sky, at })
       at: which part stays in view when the picture is cropped (0 top, 1 foot)
     L.load(function (pass) { return address; }, ready)      L.to({ pass: strength }, speed)
     L.box()   { x, y, w, h }: where the picture lies in the canvas, in px
   Null where there is no WebGL: the page then keeps its plain picture.
   ============================================================ */
(function () {
'use strict';
var FS = ['precision highp float;uniform vec2 R;uniform vec4 box;uniform float t,D,stars;uniform vec2 sea;uniform float w[7];uniform sampler2D s0,s1,s2,s3,s4,s5,s6;uniform vec4 f[14];',
'float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}',
'vec3 g(sampler2D s,vec2 u,float k){if(k<.0005)return vec3(0.);return pow(texture2D(s,u).rgb,vec3(2.2))*k;}',
'void main(){vec2 q=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y)/D,u=(q-box.xy)/box.zw;vec2 o=u;float asp=box.z/box.w;vec3 glow=vec3(0.);',
/* the flames lean and stretch a little; the air round them shines */
'for(int i=0;i<14;i++){if(f[i].z<=0.)continue;vec2 d=vec2((o.x-f[i].x)*asp,o.y-f[i].y)/f[i].z;float k=float(i)*2.3;if(abs(d.x)<1.2&&d.y<.75&&d.y>-1.6){float up=clamp((.5-d.y)*.9,0.,1.),in_=smoothstep(1.2,.3,abs(d.x))*smoothstep(-1.6,-.8,d.y);u.x+=in_*up*up*f[i].z/asp*.16*(sin(t*5.1+k)+.6*sin(t*8.7+k*2.));u.y+=in_*up*f[i].z*.10*sin(t*6.3+k);}',
'float r=dot(d,d);glow+=f[i].w*(vec3(1.,.55,.22)*(.34*exp(-r*.55)+.10*exp(-r*.06))+vec3(1.,.42,.14)*.030*exp(-r*.008));}',
'if(o.y>sea.x&&o.y<sea.y){float z=(o.y-sea.x)/(sea.y-sea.x),e=smoothstep(0.,.1,z)*smoothstep(1.,.75,z);u+=e*vec2(sin(o.y*(420.-250.*z)+t*1.3)*.0022,sin(o.y*(300.-190.*z)-t*1.1+sin(o.x*9.)*2.)*.0016)*(.4+z);}',
'u=clamp(u,0.,1.);vec3 c=g(s0,u,w[0])+g(s1,u,w[1])+g(s2,u,w[2])+g(s3,u,w[3])+g(s4,u,w[4])+g(s5,u,w[5])+g(s6,u,w[6]);c+=glow;',
'if(stars>.001&&o.y<sea.x-.03){vec2 p=vec2(o.x*asp,o.y)*box.w/26.,id=floor(p);float a=h(id);vec2 j=vec2(h(id+3.),h(id+7.))*.8+.1;float d=length(fract(p)-j)*26.,m=pow(h(id+11.),7.);c+=step(.45,a)*stars*smoothstep(1.5,.2,d)*(.06+1.1*m)*(.75+.25*sin(t*(1.+a*3.)+a*50.))*smoothstep(sea.x-.03,sea.x-.28,o.y)*vec3(.85,.92,1.);}',
'c=1.-exp(-1.35*c);c=pow(c,vec3(.4545));c+=(h(gl_FragCoord.xy+fract(t)*91.)-.5)/120.;gl_FragColor=vec4(c,1.);}'].join('\n');
window.Lamps = function (canvas, o) {
  var gl = canvas.getContext && canvas.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'low-power' }); if (!gl) return null;
  function sh(k, s) { var x = gl.createShader(k); gl.shaderSource(x, s); gl.compileShader(x); return x; }
  var P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}')); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) return null;
  gl.useProgram(P); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); var a = gl.getAttribLocation(P, 'p'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
  var U = {}, L = function (n) { return U[n] || (U[n] = gl.getUniformLocation(P, n)); }, names = [], now = {}, want = {}, speed = {}, seen = true, going = false, lost = false, last = 0, low = 1, slow = 0, ready = false, S = {}, still = !!o.still, tex = [], turn = 0;
  function put(i, pic) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex[i] || (tex[i] = gl.createTexture())); [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(function (k) { gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); }); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); if (pic) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, pic); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0])); }
  for (var i = 0; i < 7; i++) { put(i); gl.uniform1i(L('s' + i), i); }
  S.scene = function (n) { for (var k in n) o[k] = n[k]; names = Object.keys(o.expo); };
  S.load = function (address, then) { var left = names.length, me = ++turn; ready = false; names.forEach(function (n, i) { var m = new Image(); m.onload = m.onerror = function () { if (me !== turn) return; if (m.naturalWidth && !lost) put(i, m); if (--left === 0) { ready = true; canvas.classList.add('ready'); S.draw(); S.wake(); if (then) then(); } }; m.src = address(n); }); };
  S.to = function (x, pace) { for (var n in x) { want[n] = x[n]; speed[n] = pace || .05; if (now[n] == null || still || !pace) now[n] = x[n]; } if (still) S.draw(); else S.wake(); };
  S.level = function (n) { return now[n] || 0; };
  S.box = function () { var W = canvas.clientWidth, H = canvas.clientHeight, w = Math.max(W, H * o.ratio), h = w / o.ratio; return { x: (W - w) / 2, y: (H - h) * (o.at == null ? .5 : o.at), w: w, h: h }; };
  function breath(n, t) { if (still || o.sky && o.sky.indexOf(n) >= 0) return 1; var k = names.indexOf(n) * 1.7; return 1 + .045 * Math.sin(t * 7.3 + k) + .035 * Math.sin(t * 12.1 + k * 3) + .03 * Math.sin(t * 3.1 + k * 2); }
  S.draw = function (ms) {
    if (lost || !ready) return; var t = still ? 3 : (ms || performance.now()) / 1000 % 3000, W = canvas.clientWidth, H = canvas.clientHeight; if (!W || !H) return; var r = Math.min(1.6, window.devicePixelRatio || 1) * low, cw = Math.round(W * r), ch = Math.round(H * r), b = S.box(), v = [], F = []; if (canvas.width !== cw || canvas.height !== ch) { canvas.width = cw; canvas.height = ch; }
    gl.viewport(0, 0, cw, ch); gl.uniform2f(L('R'), cw, ch); gl.uniform1f(L('D'), r); gl.uniform1f(L('t'), t); gl.uniform4f(L('box'), b.x, b.y, b.w, b.h); gl.uniform1f(L('stars'), now.stars || 0); gl.uniform2f(L('sea'), o.sea ? o.sea[0] : -9, o.sea ? o.sea[1] : -9);
    for (var i = 0; i < 7; i++) v.push(names[i] ? (now[names[i]] || 0) * breath(names[i], t) / Math.pow(2, o.expo[names[i]]) : 0); gl.uniform1fv(L('w[0]'), v);
    for (i = 0; i < 14; i++) { var f = (o.flames || [])[i], k = f ? (now[f[3]] || 0) * breath(f[3], t) : 0; F.push(f ? f[0] : 0, f ? f[1] : 0, f && k > .01 ? f[2] : 0, Math.min(1.3, k)); } gl.uniform4fv(L('f[0]'), F); gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  function step(ms) {
    if (!seen || document.hidden || still) { going = false; last = 0; return; } var dt = last ? Math.min(3, (ms - last) / 16.7) : 1; if (last && ms - last > 42) { if (++slow > 24 && low > .5) { low *= .8; slow = 0; } } else if (slow) slow -= .5; last = ms;
    for (var n in want) now[n] += (want[n] - now[n]) * (1 - Math.pow(1 - speed[n], dt)); S.draw(ms); requestAnimationFrame(step);
  }
  S.wake = function () { if (!going && seen && !still && ready) { going = true; requestAnimationFrame(step); } };
  if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { seen = e[e.length - 1].isIntersecting; S.wake(); }, { rootMargin: '80px' }).observe(canvas); document.addEventListener('visibilitychange', S.wake);
  canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); lost = true; canvas.classList.remove('ready'); }); S.scene(o); return S;
};
})();
