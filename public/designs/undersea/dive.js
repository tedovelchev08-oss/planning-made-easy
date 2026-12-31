/* ============================================================
   DIVE: the sea itself, on one canvas as big as the screen
   ------------------------------------------------------------
   Three pictures (the sea from above, its surface from below, its bed) and the water between
   them, drawn live: a waterline that can stand anywhere across the lens, shafts of sun, dust in
   the light, the net of light on the sand, and the couple's names written as light.
     var S = Dive(canvas, { over, under, bed })   addresses; ready(fn) when they are in
     S.set({...})   line, a, b, ray, upY, upH, bedY, bedH, horizon, warm, name, deep
     S.names(el)    the letters of el, where they stand      S.draw() / S.run(yes)
   Returns null where there is no WebGL.
   ============================================================ */
(function () {
'use strict';
var VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}', FS = [
'precision highp float;uniform vec2 R;uniform float t,D,line,ray,upY,upH,bedY,bedH,horizon,warm,name,deep,ratio;uniform vec3 a,b;uniform vec4 at;uniform sampler2D O,U,B,N;',
'float h(vec2 p){p=mod(floor(p+.5),289.);float x=mod((p.x*34.+1.)*p.x,289.)+p.y;x=mod((x*34.+1.)*x,289.);return fract(x/41.);}',
'float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}',
'float fb(vec2 p){float s=0.,k=.5;for(int i=0;i<3;i++){s+=k*n(p);p=p*2.03+7.1;k*=.5;}return s;}',
'float net(vec2 p,float t){p=mod(p,6.2832)-250.;vec2 i=p;float c=1.;for(int k=0;k<4;k++){float q=t*(1.-3.5/float(k+1));i=p+vec2(cos(q-i.x)+sin(q+i.y),sin(q-i.y)+cos(q+i.x));c+=1./length(vec2(p.x/(sin(i.x+q)/.005),p.y/(cos(i.y+q)/.005)));}c/=4.;c=1.17-pow(c,1.4);return clamp(pow(abs(c),8.),0.,1.);}',
/* a picture laid over the width of the screen, w px wide and hh px tall, its top at y */
'vec2 fit(vec2 q,float y,float hh){float W=R.x/D,w=max(W,hh*ratio);return vec2((q.x-W*.5)/w+.5,(q.y-y)/hh);}',
'void main(){vec2 q=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y)/D;float W=R.x/D,H=R.y/D;',
'float L=line+sin(q.x*.011+t*1.1)*11.+sin(q.x*.027-t*1.7)*5.+(fb(vec2(q.x*.012,t*.5))-.45)*26.,dl=q.y-L;vec3 col;',
'if(dl<0.&&line>-90.){vec2 u=fit(q,sin(t*.5)*5.-6.,H+12.);col=texture2D(O,u).rgb;col=mix(col,col*vec3(1.05,.94,.90)+vec3(.02,.0,.01),warm);',
/* the lip of water on the glass: it bends what stands behind it, and holds a bright thread of light */
'float e=smoothstep(-22.,0.,dl);col=mix(col,texture2D(O,u+vec2(0.,-.05*e)).rgb*vec3(.86,.98,1.02),e*.7);col+=exp(-dl*dl/7.)*.55;}',
'else{float y=q.y/H;col=mix(a,b,smoothstep(0.,1.,y));',
'float v=(q.y-upY)/upH;if(v<1.){vec2 w=vec2(fb(vec2(q.x*.010,q.y*.030)+t*.22)-.45,fb(vec2(q.x*.012,q.y*.034)+9.-t*.20)-.45);vec2 u=fit(q,upY,upH);vec3 s=texture2D(U,clamp(u+w*vec2(.035,.055)*(1.-u.y*.6),0.,1.)).rgb;float k=1.-smoothstep(.62,.98,v);col=mix(col,s*mix(vec3(1.),a*1.9,.25),k);}',
'if(q.y>bedY){vec2 u=fit(q,bedY,bedH);u.y=min(u.y,1.);vec3 s=texture2D(B,clamp(u,0.,1.)).rgb;float g=u.y-horizon,c=0.;if(g>0.){float z=.22/(g+.045);vec2 f=vec2((u.x-.5)*ratio*z*5.2,z*4.2);float pool=exp(-pow((u.x-.5)*2.1,2.)*.8)*smoothstep(0.,.10,g);c=(net(f*1.1,t*.55)*.8+net(f*.62+2.,t*.42)*.6)*pool;}s=s*(1.+c*.85)+c*vec3(.05,.10,.09);col=mix(col,s,smoothstep(0.,.26,u.y));}',
/* shafts of sun, from a point above the screen */
'vec2 o=vec2(W*.34,-H*.42);vec2 r=q-o;float th=atan(r.x,r.y),fade=exp(-max(0.,q.y)/(H*.62));float s=0.;s+=pow(fb(vec2(th*19.,t*.10)),2.6)*1.5;s+=pow(n(vec2(th*46.+3.,t*.16)),3.)*.45;col+=ray*s*fade*vec3(.36,.60,.54);',
/* dust and tiny lives, two layers */
'for(int i=0;i<2;i++){float k=float(i),c=74.+k*52.;vec2 g=vec2(q.x+sin(t*.2+k)*14.,q.y*1.+t*(5.+k*4.)+upY*(-.35-.2*k)),id=floor(g/c),f=g/c-id;float x=h(id+k*17.);vec2 j=vec2(h(id+3.1),h(id+9.7))*.7+.15;float d=length(f-j)*c,z=.7+1.3*h(id+5.);float tw=.5+.5*sin(t*(1.+x*2.)+x*40.);col+=step(.45,x)*smoothstep(z+1.1,z*.3,d)*mix(vec3(.22,.30,.30),vec3(.20,.95,.88)*(.35+1.25*tw),deep)*(.45+.4*k);}',
/* the names */
'if(name>.001){vec2 u=(q-at.xy)/at.zw;float w=(1.-name);u+=vec2(fb(q*.018+t*.35)-.45,fb(q*.018+5.-t*.3)-.45)*(vec2(5.,5.)+w*150.)/at.zw;if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){vec4 m=texture2D(N,u);float li=net(q*.014,t*.5);float g=smoothstep(.12,.55,m.g);col+=m.r*name*vec3(.34,.50,.44);col=mix(col,vec3(1.,1.,.97),g*name*(.93+.07*li));col+=g*name*li*.35;}}',
'float e=exp(-max(0.,dl)/9.)*step(-90.,line);col=mix(col,col*vec3(.55,.78,.80),e*.5);col+=exp(-dl*dl/10.)*.35*step(-90.,line);}',
'col+=(h(gl_FragCoord.xy+floor(t*8.))-.5)/160.;gl_FragColor=vec4(col,1.);}'].join('\n');

window.Dive = function (canvas, src) {
  var gl = canvas.getContext && canvas.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'low-power' }); if (!gl) return null;
  function sh(k, s) { var x = gl.createShader(k); gl.shaderSource(x, s); gl.compileShader(x); return x; }
  var P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) return null;
  gl.useProgram(P); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); var p = gl.getAttribLocation(P, 'p'); gl.enableVertexAttribArray(p); gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);
  var U = {}, L = function (n) { return U[n] || (U[n] = gl.getUniformLocation(P, n)); }, tex = [], S = {}, now = { line: -200, a: [.2, .6, .65], b: [.05, .4, .5], ray: 1, upY: 0, upH: 1, bedY: 1e5, bedH: 1, horizon: .42, warm: 0, name: 0, deep: 0, ratio: .5625, at: [0, 0, 1, 1] }, left = 3, waiting = [], going = false, born = performance.now(), low = 1, slow = 0, last = 0, lost = false;
  function put(i, pic) { gl.activeTexture(gl.TEXTURE0 + i); if (!tex[i]) { tex[i] = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex[i]); [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(function (k) { gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); }); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); } else gl.bindTexture(gl.TEXTURE_2D, tex[i]); if (pic) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, pic); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array([20, 90, 105])); }
  for (var i = 0; i < 4; i++) put(i); ['O', 'U', 'B', 'N'].forEach(function (n, k) { gl.uniform1i(L(n), k); });
  S.load = function (s) { left = 3; [s.over, s.under, s.bed].forEach(function (u, k) { var m = new Image(); m.onload = function () { if (!lost) put(k, m); done(); }; m.onerror = done; m.src = u; }); function done() { if (--left === 0) { S.draw(); waiting.splice(0).forEach(function (f) { f(); }); } } };
  S.ready = function (f) { if (left <= 0) f(); else waiting.push(f); };
  S.set = function (o) { for (var k in o) now[k] = o[k]; };
  S.names = function (el) {
    var r = el.getBoundingClientRect(), pad = 46, w = r.width + pad * 2, h = r.height + pad * 2, c = document.createElement('canvas'), k = Math.min(2, window.devicePixelRatio || 1, 2000 / w), x = c.getContext('2d'); if (r.width < 2) return; c.width = Math.round(w * k); c.height = Math.round(h * k); x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); x.scale(k, k); x.globalCompositeOperation = 'lighter'; x.textBaseline = 'alphabetic'; x.textAlign = 'center';
    [].forEach.call(el.children, function (e) { var b = e.getBoundingClientRect(), f = getComputedStyle(e), size = parseFloat(f.fontSize), X = b.left - r.left + b.width / 2 + pad, Y = b.top - r.top + b.height / 2 + size * .35 + pad; x.font = f.fontWeight + ' ' + size + 'px ' + f.fontFamily; x.shadowColor = '#f00'; x.shadowBlur = 30 * k; x.shadowOffsetX = 9000; x.fillStyle = '#f00'; [0, 1].forEach(function () { x.fillText(e.textContent, X - 9000 / k, Y); }); x.shadowColor = 'transparent'; x.fillStyle = '#0f0'; x.fillText(e.textContent, X, Y); });
    put(3, c); S.at = [-pad, -pad, w, h];
  };
  S.draw = function (time) {
    if (lost) return; time = time || performance.now(); var w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return; var r = Math.min(1.5, window.devicePixelRatio || 1) * low, cw = Math.round(w * r), ch = Math.round(h * r); if (canvas.width !== cw || canvas.height !== ch) { canvas.width = cw; canvas.height = ch; }
    gl.viewport(0, 0, cw, ch); gl.uniform2f(L('R'), cw, ch); gl.uniform1f(L('D'), r); gl.uniform1f(L('t'), (time - born) / 1000 % 2000 + 20); ['line', 'ray', 'upY', 'upH', 'bedY', 'bedH', 'horizon', 'warm', 'name', 'deep', 'ratio'].forEach(function (n) { gl.uniform1f(L(n), now[n]); }); gl.uniform3fv(L('a'), now.a); gl.uniform3fv(L('b'), now.b); gl.uniform4fv(L('at'), now.at); gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  /* a slow phone gets fewer dots, not fewer frames */
  S.paced = function (time) { if (last && time - last > 40) { if (++slow > 24 && low > .45) { low *= .75; slow = 0; } } else if (slow) slow -= .5; last = time; };
  canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); lost = true; document.body.classList.add('dry'); }); return S;
};
})();
