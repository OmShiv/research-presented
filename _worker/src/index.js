// Serves omshankar.app/research/presented/* from this repository's GitHub Pages site.
// Every other path on omshankar.app never reaches this Worker (see the route in cloudflare.config.ts).

const ORIGIN = "https://omshiv.github.io";
const ORIGIN_BASE = "/research-presented";
const PUBLIC_BASE = "/research/presented";

function toPublicPath(originPath) {
  return originPath.startsWith(ORIGIN_BASE)
    ? PUBLIC_BASE + originPath.slice(ORIGIN_BASE.length)
    : null;
}

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const rest = url.pathname.slice(PUBLIC_BASE.length);

    // The route pattern also matches /research/presentedX; hand anything outside the folder back to the site.
    if (!url.pathname.startsWith(PUBLIC_BASE) || (rest !== "" && !rest.startsWith("/"))) {
      return fetch(request);
    }
    if (rest === "") {
      return Response.redirect(`${url.origin}${PUBLIC_BASE}/${url.search}`, 301);
    }
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method not allowed", { status: 405, headers: { allow: "GET, HEAD" } });
    }

    const upstream = await fetch(`${ORIGIN}${ORIGIN_BASE}${rest}${url.search}`, {
      method: request.method,
      headers: { accept: request.headers.get("accept") || "*/*" },
      redirect: "manual",
      // Short edge cache for pages, almost none for errors, so a fresh push shows within minutes.
      cf: { cacheEverything: true, cacheTtlByStatus: { "200-299": 120, "404": 5, "500-599": 0 } },
    });

    // GitHub Pages redirects folders without a trailing slash; keep the visitor on omshankar.app.
    if (upstream.status >= 300 && upstream.status < 400 && upstream.headers.has("location")) {
      const target = new URL(upstream.headers.get("location"), `${ORIGIN}${ORIGIN_BASE}${rest}`);
      const publicPath = target.origin === ORIGIN ? toPublicPath(target.pathname) : null;
      if (publicPath) {
        return Response.redirect(`${url.origin}${publicPath}${target.search}`, upstream.status);
      }
      return upstream;
    }

    const headers = new Headers(upstream.headers);
    for (const name of ["set-cookie", "x-github-request-id", "x-fastly-request-id", "via", "x-served-by", "x-cache", "x-cache-hits", "x-timer"]) {
      headers.delete(name);
    }
    headers.set("x-content-type-options", "nosniff");
    headers.set("referrer-policy", "strict-origin-when-cross-origin");
    return new Response(upstream.body, { status: upstream.status, headers });
  },
};
