/**
 * The end-to-end test runs the app with `vite`, which knows nothing about
 * Vercel's functions. This plugin serves /api/<name> from api/<name>.ts
 * through Vite's own TypeScript loader, with the few pieces of Vercel's
 * request/response a handler uses (query, parsed JSON body, status, json,
 * send, redirect). It is loaded only when E2E_API=1 (vite.config.js), never
 * in a build.
 */
export function vercelApi() {
  return {
    name: "twofold-vercel-api",
    configureServer(server) {
      server.middlewares.use(async (req, res, next) => {
        const url = new URL(req.url ?? "/", "http://localhost");
        if (!url.pathname.startsWith("/api/")) return next();
        const name = url.pathname.slice("/api/".length);
        // only a function's own address: the app itself imports api/_lib/*.ts
        // through Vite, and those requests must reach Vite untouched
        if (!/^[a-z-]+$/.test(name)) return next();

        let mod;
        try {
          mod = await server.ssrLoadModule(`/api/${name}.ts`);
        } catch {
          res.statusCode = 404;
          return res.end();
        }

        const chunks = [];
        for await (const c of req) chunks.push(c);
        const raw = Buffer.concat(chunks).toString("utf8");
        req.query = Object.fromEntries(url.searchParams);
        req.body = (req.headers["content-type"] ?? "").includes("application/json") && raw ? JSON.parse(raw) : raw;

        res.status = (n) => { res.statusCode = n; return res; };
        res.json = (o) => {
          if (!res.getHeader("content-type")) res.setHeader("content-type", "application/json");
          res.end(JSON.stringify(o));
          return res;
        };
        res.send = (b) => { res.end(b); return res; };
        res.redirect = (n, to) => { res.statusCode = n; res.setHeader("location", to); res.end(); return res; };

        try {
          await mod.default(req, res);
        } catch (err) {
          console.error(`[e2e api] ${name} threw:`, err);
          if (!res.headersSent) { res.statusCode = 500; res.end(); }
        }
      });
    },
  };
}
