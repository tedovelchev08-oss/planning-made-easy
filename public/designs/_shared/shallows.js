/* ============================================================
   SHALLOWS: clear water over sand, seen from above
   ------------------------------------------------------------
   One canvas, as tall as the screen, that stays put while a section scrolls
   over it. The sand is the design's own picture, bent by the ripples; the
   water takes the red out of it as it gets deeper; the sun draws its net of
   light on the bottom. The edges of the water are real shorelines: they run
   up and draw back, and leave the sand wet.
     var W = Shallows(canvas, { sand: 'assets/sand.webp', tile: 660, deep: [r,g,b], reach: 320 })
     W.edges(top, bottom, page)   where the water begins and ends, in px down the canvas (off screen is
                            fine), and how far down the page the canvas is, so the sand lines up with the page's own
     W.touch(x, y)          a ring spreads from there
     W.run(yes)             draws only while it runs
   Returns null where there is no WebGL: the page then keeps its plain ground.
   ============================================================ */
(function () {
'use strict';
var VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}', FS = [
'precision highp float;uniform vec2 R;uniform float t,D,T,scroll,ox,edgeA,edgeB,reach,flat_;uniform vec3 deep;uniform vec3 ring[6];uniform sampler2D S;',
/* whole numbers only: a hash of fractions rounds differently either side of a cell, and the shore gets a step in it */
'float h(vec2 p){p=mod(floor(p+.5),289.);float x=mod((p.x*34.+1.)*p.x,289.)+p.y;x=mod((x*34.+1.)*x,289.);return fract(x/41.);}',
'float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}',
'float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}',
/* the net of light: a wave folded over itself */
'float net(vec2 p,float t){p=mod(p,6.2832)-250.;vec2 i=p;float c=1.;for(int k=0;k<5;k++){float q=t*(1.-3.5/float(k+1));i=p+vec2(cos(q-i.x)+sin(q+i.y),sin(q-i.y)+cos(q+i.x));c+=1./length(vec2(p.x/(sin(i.x+q)/.005),p.y/(cos(i.y+q)/.005)));}c/=5.;c=1.17-pow(c,1.4);return clamp(pow(abs(c),8.),0.,1.);}',
'void main(){vec2 q=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y)/D;float y=q.y+scroll;vec2 w=vec2(q.x-ox,y);',
/* the shoreline: how far into the water this point is */
'float lap=sin(t*.55)*16.+sin(t*.31+1.)*9.,wob=(fb(vec2(q.x*.006,edgeA*0.+1.))-.5)*110.+sin(q.x*.017+t*.4)*7.,wob2=(fb(vec2(q.x*.006+9.,4.))-.5)*110.+sin(q.x*.015-t*.36)*7.;',
'float a=q.y-edgeA-wob-lap,b=edgeB-q.y-wob2+lap,d=min(a,b);',
'float k=smoothstep(0.,reach,d),wet=smoothstep(-70.,-4.,d);if(d<-72.){gl_FragColor=vec4(0.);return;}',
'float rr=0.;vec2 rn=vec2(0.);for(int i=0;i<6;i++){float age=ring[i].z;if(age>0.&&age<4.){vec2 v=w-ring[i].xy;float l=length(v)+.01,e=(l-age*95.)/16.,g=exp(-e*e)*exp(-age*.9);rr+=g*sin(e*3.);rn+=v/l*g*cos(e*3.);}}',
'vec2 bend=vec2(fb(w*.018+t*.16)-.5,fb(w*.018+vec2(5.2,-t*.15))-.5)*(3.+17.*k)*step(0.,d)+rn*9.*step(0.,d);',
'vec3 sand=texture2D(S,(w+bend)/T).rgb;float c=(net((w+bend*.6)*.0135,t*.42)*.65+net((w+bend*.6)*.0072+2.,t*.33)*.55)*smoothstep(4.,90.,d);',
'vec3 col=sand*mix(vec3(1.),vec3(.74,.68,.64),wet);',
'if(d>0.){vec3 tr=mix(vec3(1.),deep*1.75,pow(k,.75));col=mix(col*tr,deep*(.82+.36*fb(w*.004+t*.02)),.60*k);col+=c*vec3(.62,.60,.44)*(1.-.35*k)*flat_;float gl=pow(fb(w*vec2(.022,.05)+vec2(t*.2,-t*.13)),5.)*1.5;col+=gl*.35*k;col+=max(0.,rr)*.16;',
/* foam: a bright running edge, and lace torn out of it behind */
'float ed=exp(-d*d/60.),lace=smoothstep(.52,.70,fb(w*.045+vec2(0.,t*.10)))*exp(-d/46.)+smoothstep(.60,.72,fb(w*.075-t*.06))*exp(-abs(d-54.-10.*sin(t*.5))/20.)*.8;col=mix(col,vec3(1.,.985,.96),clamp(ed*.9+lace*.85,0.,.96));}',
'float al=d>0.?1.:wet*.9;gl_FragColor=vec4(col*al,al);}'].join('\n');

window.Shallows = function (canvas, o) {
  var gl = canvas.getContext && canvas.getContext('webgl', { alpha: true, antialias: false, powerPreference: 'low-power' }); if (!gl) return null;
  function sh(k, s) { var x = gl.createShader(k); gl.shaderSource(x, s); gl.compileShader(x); return x; }
  var P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) return null;
  gl.useProgram(P); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); var at = gl.getAttribLocation(P, 'p'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  var U = {}; ['R', 't', 'D', 'T', 'scroll', 'ox', 'edgeA', 'edgeB', 'reach', 'flat_', 'deep', 'ring', 'S'].forEach(function (n) { U[n] = gl.getUniformLocation(P, n); });
  var tex = gl.createTexture(), ready = false, going = false, ea = 0, eb = 0, off = 0, rings = [], born = performance.now(), W = {}, low = 1, slow = 0, last = 0, i = new Image();
  i.onload = function () { var s = 1024, c = document.createElement('canvas'); c.width = c.height = s; c.getContext('2d').drawImage(i, 0, 0, s, s); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, c); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); ready = true; W.draw(); if (o.ready) o.ready(); }; i.src = o.sand;
  canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); ready = going = false; });
  W.draw = function (now) {
    if (!ready) return; now = now || performance.now(); var w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return; var r = Math.min(1.5, window.devicePixelRatio || 1) * low, cw = Math.round(w * r), ch = Math.round(h * r); if (canvas.width !== cw || canvas.height !== ch) { canvas.width = cw; canvas.height = ch; }
    gl.viewport(0, 0, cw, ch); gl.uniform2f(U.R, cw, ch); gl.uniform1f(U.D, r); gl.uniform1f(U.t, (now - born) / 1000 + 20); gl.uniform1f(U.T, o.tile || 660); gl.uniform1f(U.scroll, off); gl.uniform1f(U.ox, (w - (o.tile || 660)) / 2); gl.uniform1f(U.edgeA, ea); gl.uniform1f(U.edgeB, eb); gl.uniform1f(U.reach, o.reach || 320); gl.uniform1f(U.flat_, o.light == null ? 1 : o.light); gl.uniform3fv(U.deep, o.deep || [.05, .48, .52]);
    var q = new Float32Array(18); rings.forEach(function (x, n) { q[n * 3] = x[0]; q[n * 3 + 1] = x[1]; q[n * 3 + 2] = (now - x[2]) / 1000; }); gl.uniform3fv(U.ring, q); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  function step(now) { if (!going) return; if (last && now - last > 40) { if (++slow > 24 && low > .5) { low *= .75; slow = 0; } } else if (slow) slow -= .5; last = now; W.draw(now); requestAnimationFrame(step); }      /* a slow phone gets fewer dots, not fewer frames */
  W.edges = function (a, b, moved) { ea = a; eb = b; off = moved || 0; };
  W.touch = function (x, y) { rings.unshift([x - (canvas.clientWidth - (o.tile || 660)) / 2, y + off, performance.now()]); rings.length = Math.min(6, rings.length); };
  W.run = function (yes) { if (yes === going) return; going = yes; if (yes) { last = 0; requestAnimationFrame(step); } };
  return W;
};
})();
