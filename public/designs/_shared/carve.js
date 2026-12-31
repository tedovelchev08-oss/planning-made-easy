/* ============================================================
   CARVE: real letters, cut into the stone
   ------------------------------------------------------------
   The page's own words are turned into V-shaped cuts. Each letter is
   drawn once, the distance from its edge gives the depth of the cut at
   every point, and the light then does the rest: the wall facing the sun
   is bright, the other is dark, and the near lip throws a shadow into the
   cut. It works for any name in any alphabet, since it starts from the
   letters the browser draws.

   The words stay in the page for readers and screen readers; the drawing
   lies over them. Without WebGL nothing happens here and the letters keep
   the simpler cut that stone.css gives them.

     Carve(element, style)   prepares a line; null if it can't. style: 'cut' (default), or
                             'stitch' for letters embroidered in silk
       .cut(ms, dust)        cuts it from left to right
       .whole()              there already, no show
       .light(angle)         moves the sun (radians)
       .gild(ms)             lays gold leaf into a cut, over the paint

     Carve.picture(element, style, motif, tones)
                             the same for a picture from motifs.js, sewn ('stitch') or raised from the
                             stone ('relief'); tones: { name: [r, g, b] }. Has .cut(ms, dust) and .whole().
   ============================================================ */
(function () {
  'use strict';

  var GL_VERT = 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x,1.-p.y);gl_Position=vec4(p*2.-1.,0.,1.);}';
  /* T: the slope of the wall (x, y), the depth, and how much of the pixel is letter */
  var GL_FRAG = 'precision highp float;varying vec2 v;uniform sampler2D T;uniform vec2 size;uniform float deep,sun,front,soft,gilt;uniform vec3 paint;' +
    'const float WALL=1.15;' +
    'float hash(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453);}' +
    'float how(vec2 q){return clamp((front-q.x)/soft,0.,1.);}' +
    'float at(vec2 q){return max(texture2D(T,q).b-(1.-how(q)),0.)*deep;}' +
    'void main(){vec4 t=texture2D(T,v);float c=how(v);float d=at(v);if(t.a<.01||c<=0.)discard;' +
    'float a=t.a*(c<1.?smoothstep(0.,1.5,d):1.);' +
    'vec2 slope=(t.rg*2.-1.)*WALL;vec3 n=normalize(vec3(-slope,1.));' +
    'float el=.62;vec3 L=vec3(cos(sun)*cos(el),-sin(sun)*cos(el),sin(el));' +
    'float lit=1.;for(int i=1;i<=18;i++){float s=deep*WALL/tan(el)*float(i)/18.;vec2 q=v+L.xy*s/size;' +
    'float over=(d*WALL-s*tan(el))-at(q)*WALL;lit=min(lit,1.-smoothstep(0.,deep*.10,over));}' +
    'float grain=.94+.12*hash(floor(v*size));' +
    'float sunlight=max(dot(n,L),0.)*lit;float open=1.-.38*clamp(d/deep,0.,1.);' +
    'vec3 col=paint*(.50*open+1.02*sunlight)*grain;' +
    // leaf, laid from the left: worn off here and there, where the red ground shows, as on old inscriptions
    'float wear=hash(floor(v*size/2.))*.5+hash(floor(v*size/7.))*.5;float g=smoothstep(0.,.14,gilt-v.x-.05*wear)*smoothstep(.02,.16,t.b+.10*wear);' +
    'vec3 hv=normalize(L+vec3(0.,0.,1.));float glint=pow(max(dot(n,hv),0.),9.);float sky=.5+.5*n.y;' +
    'vec3 leaf=mix(vec3(.27,.155,.05),vec3(.78,.575,.29),clamp(.22+.62*sunlight+.25*sky*open,0.,1.))+vec3(1.,.90,.68)*glint*lit*.38;' +
    'col=mix(col,leaf*(.93+.14*wear),g*.96);' +
    'float edge=(1.-smoothstep(0.,.16,t.b));col=mix(col,vec3(1.,.985,.95)*(.42+.85*sunlight),edge*.55);' +
    'gl_FragColor=vec4(col*a,a);}';

  /* EMBROIDERED: the same letters in satin stitch. Threads lie side by side at one slant, the letter is padded
     underneath so it stands up from the cloth, each thread has its own shine and ends where it likes. */
  var GL_STITCH = 'precision highp float;varying vec2 v;uniform sampler2D T;uniform vec2 size;uniform float deep,sun,front,soft;uniform vec3 paint;uniform float pitch;uniform vec2 run;' +
    'float hash(float q){return fract(sin(q*91.7)*43758.5453);}' +
    'void main(){vec4 t=texture2D(T,v);if(t.a<.01)discard;vec2 px=v*size;vec2 across=vec2(-run.y,run.x);float u=dot(px,across)/pitch;float id=floor(u),f=fract(u)-.5;' +
    'float along=dot(px,run);float h=hash(id);if(v.x>front-.02*h)discard;float d=t.b*deep;' +
    'float a=t.a*smoothstep(0.,1.2,d+1.1-1.7*h);if(a<.02)discard;' +
    'float puff=clamp(d/min(deep,pitch*5.),0.,1.);vec2 slope=(t.rg*2.-1.)*(1.-puff)*1.5;' +
    'vec3 n=normalize(vec3(-slope+across*f*1.9,1.));vec3 L=vec3(cos(sun)*.72,-sin(sun)*.72,.69);' +
    'vec3 tangent=normalize(vec3(run,0.)-n*dot(vec3(run,0.),n));vec3 half_=normalize(L+vec3(0.,0.,1.));float th=dot(tangent,half_);' +
    'float shine=pow(sqrt(max(1.-th*th,0.)),26.)*max(dot(n,L),0.);' +
    'float gap=1.-.55*smoothstep(.30,.5,abs(f));float fibre=.92+.16*hash(floor(along/3.)+id*17.);' +
    'vec3 col=paint*(.40+.78*max(dot(n,L),0.))*gap*fibre*(.86+.28*h)+mix(paint,vec3(1.),.55)*shine*(.12+.24*h)*gap;' +
    'gl_FragColor=vec4(col*a,a);}';

  /* RAISED: a picture standing out of the stone. Only its light and its shade are drawn, over the marble itself. */
  var GL_RELIEF = 'precision highp float;varying vec2 v;uniform sampler2D T;uniform vec2 size;uniform float deep,sun,front,soft;uniform vec3 paint;' +
    'float hash(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453);}' +
    'void main(){vec4 t=texture2D(T,v);float c=clamp((front-v.x)/soft,0.,1.);if(t.a<.01||c<=0.)discard;' +
    'float up=clamp(t.b,0.,1.);vec2 slope=-(t.rg*2.-1.)*(1.25*(1.-up)+.12);vec3 n=normalize(vec3(-slope*c,1.));' +
    'float el=.66;vec3 L=vec3(cos(sun)*cos(el),-sin(sun)*cos(el),sin(el));float s=max(dot(n,L),0.)/L.z;' +
    'float dark=clamp((1.-s)*.62,0.,.62),light=clamp((s-1.)*1.5,0.,.85);float body=.10*c;' +
    'vec3 col=vec3(.31,.25,.19)*dark+vec3(1.,.992,.965)*(light+body);float a=clamp(dark+light+body,0.,1.)*t.a;' +
    'gl_FragColor=vec4(min(col,vec3(1.))*t.a*(.97+.05*hash(floor(v*size))),a);}';

  var gl, prog, progs = {}, locs = {}, loc = {}, sheet;
  function use(name) { prog = progs[name]; loc = locs[name]; gl.useProgram(prog); }
  function start() {
    if (gl !== undefined) return gl;
    sheet = document.createElement('canvas');
    try { gl = sheet.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false }) || null; } catch (e) { gl = null; }
    if (!gl) return null;
    var good = [['cut', GL_FRAG], ['stitch', GL_STITCH], ['relief', GL_RELIEF]].every(function (style) {
      var p = gl.createProgram(), at = {};
      [[gl.VERTEX_SHADER, GL_VERT], [gl.FRAGMENT_SHADER, style[1]]].forEach(function (x) { var s = gl.createShader(x[0]); gl.shaderSource(s, x[1]); gl.compileShader(s); gl.attachShader(p, s); });
      gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return false;
      ['T', 'size', 'deep', 'sun', 'front', 'soft', 'paint', 'pitch', 'run', 'gilt'].forEach(function (k) { at[k] = gl.getUniformLocation(p, k); });
      progs[style[0]] = p; locs[style[0]] = at; return true;
    });
    if (!good) { gl = null; return null; }
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    sheet.addEventListener('webglcontextlost', function () { gl = null; });
    return gl;
  }

  /* how far every point of the letters is from their edge (Felzenszwalb), to a fraction of a pixel */
  function distances(alpha, w, h) {
    var FAR = 1e12, g = new Float64Array(w * h), i, x, y, n = Math.max(w, h), f = new Float64Array(n), z = new Float64Array(n + 1), v = new Uint16Array(n);
    for (i = 0; i < g.length; i++) { var a = alpha[i * 4 + 3] / 255; g[i] = a === 1 ? FAR : a === 0 ? 0 : Math.pow(Math.max(0, a - 0.5), 2); }
    function pass(o, step, len) {
      var q, k = 0, s, r; v[0] = 0; z[0] = -FAR; z[1] = FAR; f[0] = g[o];
      for (q = 1; q < len; q++) {
        f[q] = g[o + q * step];
        do { r = v[k]; s = (f[q] - f[r] + q * q - r * r) / (q - r) / 2; } while (s <= z[k] && --k > -1);
        k++; v[k] = q; z[k] = s; z[k + 1] = FAR;
      }
      for (q = 0, k = 0; q < len; q++) { while (z[k + 1] < q) k++; r = v[k]; g[o + q * step] = f[r] + (q - r) * (q - r); }
    }
    for (x = 0; x < w; x++) pass(x, w, h);
    for (y = 0; y < h; y++) pass(y * w, 1, w);
    for (i = 0; i < g.length; i++) g[i] = Math.sqrt(g[i]);
    return g;
  }

  /* what a drawn shape looks like from the side: its slopes and depth, ready for the light */
  function heights(c, W, H) {
    var alpha = c.getImageData(0, 0, W, H).data, d = distances(alpha, W, H), deep = 0, i, x, y;
    for (i = 0; i < d.length; i++) if (d[i] > deep) deep = d[i];
    if (deep < 1) return null;
    // smooth walls: without this a curve shows every pixel step as a rib
    for (var pass = 0; pass < 2; pass++) { var b = Float32Array.from(d); for (y = 1; y < H - 1; y++) for (x = 1; x < W - 1; x++) { i = y * W + x; if (b[i] > 1) d[i] = (b[i] * 4 + (b[i - 1] + b[i + 1] + b[i - W] + b[i + W]) * 2 + b[i - 1 - W] + b[i + 1 - W] + b[i - 1 + W] + b[i + 1 + W]) / 16; } }
    var tex = new Uint8Array(W * H * 4), edge = [];
    for (y = 1; y < H - 1; y++) for (x = 1; x < W - 1; x++) {
      i = y * W + x; if (!alpha[i * 4 + 3]) continue;
      var gx = (d[i + 1] - d[i - 1]) * 0.25 + (d[i + 1 - W] - d[i - 1 - W] + d[i + 1 + W] - d[i - 1 + W]) * 0.125;
      var gy = (d[i + W] - d[i - W]) * 0.25 + (d[i + W - 1] - d[i - W - 1] + d[i + W + 1] - d[i - W + 1]) * 0.125;
      // a wall is as steep at its lip as further down
      if (d[i] < 1.5) { var len = Math.sqrt(gx * gx + gy * gy) || 1; gx /= len; gy /= len; }
      tex[i * 4] = 127.5 + 127.5 * Math.max(-1, Math.min(1, -gx)); tex[i * 4 + 1] = 127.5 + 127.5 * Math.max(-1, Math.min(1, -gy));
      tex[i * 4 + 2] = Math.min(255, d[i] / deep * 255); tex[i * 4 + 3] = alpha[i * 4 + 3];
      if (d[i] > 0.4 && d[i] < 1.6 && (i * 7919) % 11 === 0) edge.push(x, y);
    }
    var texture = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, W, H, 0, gl.RGBA, gl.UNSIGNED_BYTE, tex);
    [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(function (p) { gl.texParameteri(gl.TEXTURE_2D, p[0], p[1]); });
    return { texture: texture, deep: deep, edge: edge };
  }

  function Carve(el, style) {
    style = style || 'cut';
    if (!el || !el.textContent.trim() || !start()) return null;
    if (el.classList.contains('tf-editable') || el.querySelector('.tf-editable')) return null;
    var box = el.getBoundingClientRect(); if (!box.width) return null;
    var css = getComputedStyle(el), size = parseFloat(css.fontSize), pad = Math.ceil(size * 0.12);
    var k = Math.min(3, Math.max(2, window.devicePixelRatio || 1)), W = Math.ceil((box.width + 2 * pad) * k), H = Math.ceil((box.height + 2 * pad) * k);
    if (W * H > 3.2e6) { var less = Math.sqrt(3.2e6 / (W * H)); k *= less; W = Math.floor(W * less); H = Math.floor(H * less); }
    if (W > gl.getParameter(gl.MAX_TEXTURE_SIZE)) return null;

    // the letters, exactly where the page has put them
    var pen = document.createElement('canvas'); pen.width = W; pen.height = H;
    var c = pen.getContext('2d', { willReadFrequently: true });
    c.scale(k, k); c.translate(pad - box.left, pad - box.top); c.textBaseline = 'alphabetic';
    var walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), node, range = document.createRange();
    while ((node = walk.nextNode())) {
      var s = getComputedStyle(node.parentElement), up = s.textTransform === 'uppercase';
      c.font = s.fontStyle + ' ' + s.fontWeight + ' ' + s.fontSize + ' ' + s.fontFamily;
      var bold = parseFloat(s.webkitTextStrokeWidth) || 0; if (bold) { c.lineWidth = bold; c.lineJoin = 'round'; } // a hairline face can be given weight in the CSS
      var m = c.measureText('H'), up1 = m.fontBoundingBoxAscent, down = m.fontBoundingBoxDescent, i = 0;
      Array.from(node.nodeValue).forEach(function (chr) {
        range.setStart(node, i); range.setEnd(node, i + chr.length); i += chr.length;
        if (!chr.trim()) return;
        var r = range.getBoundingClientRect();
        var glyph = up ? chr.toLocaleUpperCase(document.documentElement.lang || undefined) : chr, base = r.top + (r.height - up1 - down) / 2 + up1;
        c.fillText(glyph, r.left, base); if (bold) c.strokeText(glyph, r.left, base);
      });
    }
    var made = heights(c, W, H); if (!made) return null;
    var texture = made.texture, deep = made.deep, edge = made.edge;

    var show = document.createElement('canvas'), to = show.getContext('2d'); show.width = W; show.height = H; show.className = 'carved'; show.setAttribute('aria-hidden', 'true');
    show.style.cssText = 'left:' + -pad + 'px;top:' + -pad + 'px;width:' + W / k + 'px;height:' + H / k + 'px';
    var rgb = (css.getPropertyValue('--paint') || '').trim().split(/\s+/).map(Number); if (rgb.length !== 3) rgb = [150, 42, 28];
    el.classList.add('is-carved'); el.appendChild(show);

    var self = { el: el, sun: Carve.sun, front: 0, soft: 0.22, gilt: 0, live: true };
    self.draw = function () {
      if (!gl || !self.live) return;
      if (sheet.width < W) sheet.width = W; if (sheet.height < H) sheet.height = H;
      gl.viewport(0, sheet.height - H, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.bindTexture(gl.TEXTURE_2D, texture);
      use(style); if (loc.pitch) gl.uniform1f(loc.pitch, Math.max(3, size * k * 0.026)); if (loc.run) gl.uniform2f(loc.run, 0.8, -0.6); if (loc.gilt) gl.uniform1f(loc.gilt, self.gilt * 1.2);
      gl.uniform2f(loc.size, W, H); gl.uniform1f(loc.deep, deep); gl.uniform1f(loc.sun, self.sun); gl.uniform1f(loc.front, self.front); gl.uniform1f(loc.soft, self.soft);
      gl.uniform3f(loc.paint, rgb[0] / 255, rgb[1] / 255, rgb[2] / 255); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      to.clearRect(0, 0, W, H); to.drawImage(sheet, 0, 0, W, H, 0, 0, W, H);
    };
    self.whole = function () { self.front = 1 + self.soft; self.draw(); };
    self.gild = function (ms) {
      if (!ms) { self.gilt = 1; self.draw(); return; }
      var from = performance.now();
      (function step(now) { if (!self.live) return; self.gilt = Math.min(1, Math.max(0, (now - from) / ms)); self.draw(); if (self.gilt < 1) requestAnimationFrame(step); })(from);
    };
    self.light = function (a) { self.sun = a; self.draw(); };
    self.cut = function (ms, dust) {
      var from = performance.now(), last = 0;
      return new Promise(function (done) {
        (function step(now) {
          if (!self.live) return done();
          var t = Math.min(1, Math.max(0, (now - from) / ms)); self.front = t * (1 + self.soft); self.draw();
          if (dust && edge.length) {
            var r = show.getBoundingClientRect(), a = (self.front - self.soft) * W, b = self.front * W, n = 0;
            for (var tries = 0; tries < 60 && n < 7; tries++) { var e = (Math.random() * edge.length / 2 | 0) * 2; if (edge[e] > a && edge[e] < b) { dust(r.left + edge[e] / k, r.top + edge[e + 1] / k); n++; } }
          }
          last = now; if (t < 1) requestAnimationFrame(step); else done();
        })(from);
      });
    };
    self.remove = function () { self.live = false; if (gl) gl.deleteTexture(texture); if (show.parentNode) show.parentNode.removeChild(show); el.classList.remove('is-carved'); };
    return self;
  }
  /* A picture: many small shapes, each with its own colour and slant, one after the other. Everything is kept on one
     canvas, and the shapes that are finished are let go. */
  Carve.picture = function (el, style, motif, tones) {
    if (!el || !motif || !start()) return null;
    var wide = el.clientWidth; if (!wide) return null;
    var k = Math.min(3, Math.max(2, window.devicePixelRatio || 1)), z = wide * k / motif.w, W = Math.round(motif.w * z), H = Math.round(motif.h * z);
    var show = document.createElement('canvas'), to = show.getContext('2d'), done = document.createElement('canvas'), base = done.getContext('2d');
    show.width = done.width = W; show.height = done.height = H; show.className = 'pictured'; show.setAttribute('aria-hidden', 'true'); show.style.cssText = 'display:block;width:100%;height:auto';
    el.textContent = ''; el.appendChild(show);
    var pen = document.createElement('canvas'), c = pen.getContext('2d', { willReadFrequently: true }), live = true, n = motif.shapes.length;

    function ready(s) {
      var nums = s.box || s.d.match(/-?\d+(\.\d+)?/g).map(Number), x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, i;
      for (i = 0; i < nums.length; i += 2) { x0 = Math.min(x0, nums[i]); x1 = Math.max(x1, nums[i]); y0 = Math.min(y0, nums[i + 1]); y1 = Math.max(y1, nums[i + 1]); }
      var X = Math.floor(x0 * z) - 3, Y = Math.floor(y0 * z) - 3, w = Math.ceil(x1 * z) + 3 - X, h = Math.ceil(y1 * z) + 3 - Y;
      pen.width = w; pen.height = h; c.setTransform(z, 0, 0, z, -X, -Y); if (s.draw) s.draw(c); else c.fill(new Path2D(s.d), 'evenodd');
      var m = heights(c, w, h); if (!m) return null;
      return { x: X, y: Y, w: w, h: h, m: m, clip: s.clip && s.clip.map(function (v, i) { return Math.round(v * z) - (i % 2 ? Y : X); }), rgb: tones[s.tone] || tones.all || [150, 42, 28], run: s.run };
    }
    function put(l, ctx, front) {
      if (!gl) return;
      if (sheet.width < l.w) sheet.width = l.w; if (sheet.height < l.h) sheet.height = l.h;
      gl.viewport(0, sheet.height - l.h, l.w, l.h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.bindTexture(gl.TEXTURE_2D, l.m.texture); use(style);
      if (loc.pitch) gl.uniform1f(loc.pitch, Math.max(2.8, k * 1.15)); if (loc.run) gl.uniform2f(loc.run, Math.cos(l.run), Math.sin(l.run));
      gl.uniform2f(loc.size, l.w, l.h); gl.uniform1f(loc.deep, l.m.deep); gl.uniform1f(loc.sun, Carve.sun); gl.uniform1f(loc.soft, 0.3); gl.uniform1f(loc.front, front * 1.3);
      gl.uniform3f(loc.paint, l.rgb[0] / 255, l.rgb[1] / 255, l.rgb[2] / 255); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); 
      var p = l.clip || [0, 0, l.w, l.h], pw = p[2] - p[0], ph = p[3] - p[1]; // clip: only this part of the shape is wanted, the rest lies under another
      ctx.drawImage(sheet, p[0], p[1], pw, ph, l.x + p[0], l.y + p[1], pw, ph);
    }
    function finish(l) { if (l) { put(l, base, 1); if (gl) gl.deleteTexture(l.m.texture); } }
    var self = { el: el };
    self.whole = function () { motif.shapes.forEach(function (s) { finish(ready(s)); }); to.clearRect(0, 0, W, H); to.drawImage(done, 0, 0); };
    self.cut = function (ms, dust) {
      var from = performance.now(), each = Math.max(260, ms / n * 3), gap = n > 1 ? (ms - each) / (n - 1) : 0, open = [], next = 0;
      return new Promise(function (over) {
        (function step(now) {
          if (!live) { open.forEach(function (o) { if (o.l && gl) gl.deleteTexture(o.l.m.texture); }); return over(); }
          var t = now - from, made = 0;
          while (next < n && next * gap <= t && made < 4) { open.push({ l: ready(motif.shapes[next]), at: next * gap }); next++; made++; }
          while (open.length && t >= open[0].at + each) finish(open.shift().l);
          to.clearRect(0, 0, W, H); to.drawImage(done, 0, 0);
          var r = dust && show.getBoundingClientRect();
          open.forEach(function (o) {
            if (!o.l) return; var q = Math.max(0, Math.min(1, (t - o.at) / each)); put(o.l, to, q);
            if (dust && Math.random() < .55) dust(r.left + (o.l.x + o.l.w * q) / k, r.top + (o.l.y + o.l.h * Math.random()) / k);
          });
          if (next < n || open.length) requestAnimationFrame(step); else over();
        })(from);
      });
    };
    self.remove = function () { live = false; if (show.parentNode) show.parentNode.removeChild(show); };
    return self;
  };
  Carve.sun = 2.36; // the upper left, like every relief on the page
  window.Carve = Carve;
})();
