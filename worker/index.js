// Cloudflare Worker for hutchingsgallery: serves the Hugo site from ./public and handles
// the contact form at POST /api/contact by sending the message through Resend.
//
// Worker secrets (Cloudflare dashboard or `wrangler secret put NAME`), never committed:
//   RESEND_API_KEY  the Resend API key
//   EMAIL_FROM      the sender, on a domain verified in Resend, in "Name <address>" form;
//                   passed to Resend's "from" field unchanged
//   EMAIL_TO        where messages go: one address, or several separated by commas
// No email address belongs in this file or in wrangler.jsonc.

const LIMITS = { name: 120, email: 254, subject: 160, message: 5000 };
const EMAIL_RE = /^[^\s@<>()",;:]+@[^\s@<>()",;:]+\.[^\s@<>()",;:]{2,}$/;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/contact") {
      if (request.method !== "POST") {
        return new Response("Method not allowed", { status: 405, headers: { Allow: "POST" } });
      }
      return handleContact(request, env, url);
    }
    return env.ASSETS.fetch(request);
  },
};

async function handleContact(request, env, url) {
  const wantsJson = (request.headers.get("Accept") || "").includes("application/json");
  const reply = (ok, error, status = ok ? 200 : 400) => {
    if (wantsJson) {
      return Response.json(ok ? { ok: true } : { ok: false, error }, { status });
    }
    // Without JavaScript the browser posted the form itself: send it back to a page.
    return Response.redirect(new URL(ok ? "/contact/sent/" : "/contact/?error=1", url), 303);
  };

  // Only accept posts from this site's own pages.
  const origin = request.headers.get("Origin");
  if (origin && new URL(origin).host !== url.host) return reply(false, "Bad origin.");

  let form;
  try {
    form = await request.formData();
  } catch {
    return reply(false, "The form could not be read.");
  }
  const field = (k) => String(form.get(k) || "").trim();

  // Bots: a hidden field people never see, and a form filled in faster than a person could.
  if (field("website")) return reply(true);
  const started = Number(field("t"));
  if (started && Date.now() - started < 3000) return reply(true);

  const name = field("name").replace(/[\r\n]+/g, " ");
  const email = field("email");
  const subject = field("subject").replace(/[\r\n]+/g, " ");
  const message = field("message");

  if (!name || name.length > LIMITS.name) return reply(false, "Please give your name.");
  // The visitor's address becomes Reply-To, so check it before Resend sees it.
  if (!email) return reply(false, "Please give your email address, so the family can write back.");
  if (email.length > LIMITS.email || !EMAIL_RE.test(email)) {
    return reply(false, "That email address does not look right. Please check it and try again.");
  }
  if (subject.length > LIMITS.subject) return reply(false, "The subject is too long.");
  if (!message || message.length > LIMITS.message) return reply(false, "Please write a message (up to 5,000 characters).");

  const from = String(env.EMAIL_FROM || "").trim();
  const to = String(env.EMAIL_TO || "").split(",").map((a) => a.trim()).filter(Boolean);
  const missing = [
    ["RESEND_API_KEY", String(env.RESEND_API_KEY || "").trim()],
    ["EMAIL_FROM", from],
    ["EMAIL_TO", to.length ? "set" : ""],
  ].filter(([, v]) => !v).map(([k]) => k);
  if (missing.length) {
    console.error(`Contact form: Worker secret missing or blank: ${missing.join(", ")}`);
    return reply(false, "The message could not be sent. Please try again later.", 500);
  }
  // Log only the positions of bad entries, not the addresses themselves.
  const badTo = to.map((a, i) => (EMAIL_RE.test(a) && a.length <= LIMITS.email ? 0 : i + 1)).filter(Boolean);
  if (badTo.length) {
    console.error(`Contact form: Worker secret EMAIL_TO has an invalid address at position ${badTo.join(", ")} of ${to.length}`);
    return reply(false, "The message could not be sent. Please try again later.", 500);
  }

  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      from,
      to,
      reply_to: email,
      subject: `[Hutchings Gallery] ${subject || `Message from ${name}`}`,
      text: `From: ${name} <${email}>\n\n${message}\n\n-- \nSent from the contact page of ${url.host}`,
    }),
  });
  if (!res.ok) {
    console.error("Resend error", res.status, await res.text());
    return reply(false, "The message could not be sent. Please try again later.");
  }
  return reply(true);
}
