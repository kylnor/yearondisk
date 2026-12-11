// yearondisk.com: zero-tracking static site served on Cloudflare Workers.
// Redirects www and http to https://yearondisk.com and enforces strict security headers.

const CANONICAL_HOST = "yearondisk.com";

const BASE_HEADERS = {
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "strict-origin-when-cross-origin",
  "Permissions-Policy": "camera=(), microphone=(), geolocation=(), interest-cohort=()",
  "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
  "X-Frame-Options": "DENY",
  "Content-Security-Policy":
    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'",
};

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    const wrongHost = url.hostname !== CANONICAL_HOST && url.hostname.endsWith(CANONICAL_HOST);
    if (wrongHost || url.protocol === "http:") {
      url.hostname = CANONICAL_HOST;
      url.protocol = "https:";
      return Response.redirect(url.toString(), 301);
    }

    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    for (const [k, v] of Object.entries(BASE_HEADERS)) out.headers.set(k, v);
    const cc = out.headers.get("Cache-Control");
    if (!cc || !/no-transform/.test(cc)) {
      out.headers.set("Cache-Control", cc ? `${cc}, no-transform` : "no-transform");
    }
    return out;
  },
};
