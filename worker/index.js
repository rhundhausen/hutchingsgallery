// Cloudflare Worker for hutchingsgallery: serves the Hugo site from ./public and handles
// the contact form at POST /api/contact by sending the message through Resend.
//
// Settings (Cloudflare dashboard or `wrangler secret put NAME`), never committed:
//   RESEND_API_KEY  the Resend API key
//   CONTACT_TO      where messages go (kept out of the repo and the page on purpose)
// Plain vars in wrangler.jsonc:
//   CONTACT_FROM    the sender, on a domain verified in Resend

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
  const reply = (ok, error) => {
    if (wantsJson) {
      return Response.json(ok ? { ok: true } : { ok: false, error }, { status: ok ? 200 : 400 });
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
  if (!EMAIL_RE.test(email) || email.length > LIMITS.email) return reply(false, "Please check your email address.");
  if (subject.length > LIMITS.subject) return reply(false, "The subject is too long.");
  if (!message || message.length > LIMITS.message) return reply(false, "Please write a message (up to 5,000 characters).");

  if (!env.RESEND_API_KEY || !env.CONTACT_TO || !env.CONTACT_FROM) {
    return reply(false, "The contact form is not set up yet.");
  }

  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      from: env.CONTACT_FROM,
      to: [env.CONTACT_TO],
      reply_to: email,
      subject: `LaVere Hutchings website: ${subject || `message from ${name}`}`,
      text: `From: ${name} <${email}>\n\n${message}\n\n-- \nSent from the contact page of ${url.host}`,
    }),
  });
  if (!res.ok) {
    console.error("Resend error", res.status, await res.text());
    return reply(false, "The message could not be sent. Please try again later.");
  }
  return reply(true);
}
