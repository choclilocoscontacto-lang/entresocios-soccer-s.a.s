// Comentan la palabra en un reel -> les llega el link al DM (API oficial de Instagram).
// Secretos (los pone el usuario): IG_TOKEN, APP_SECRET. Variable: VERIFY_TOKEN.
import { buscar } from "./coincidir.js";
import PALABRAS from "../palabras.json";

const API = "https://graph.instagram.com/v21.0";

async function token(env) {
  return (env.KV && (await env.KV.get("ig_token"))) || env.IG_TOKEN;
}

async function firmaValida(req, cuerpo, env) {
  if (!env.APP_SECRET) return true;
  const firma = req.headers.get("x-hub-signature-256") || "";
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(env.APP_SECRET),
    { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const mac = await crypto.subtle.sign("HMAC", k, new TextEncoder().encode(cuerpo));
  const hex = [...new Uint8Array(mac)].map((b) => b.toString(16).padStart(2, "0")).join("");
  return firma === "sha256=" + hex;
}

async function post(url, datos, tk) {
  const r = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: "Bearer " + tk },
    body: JSON.stringify(datos),
  });
  if (!r.ok) console.log("error", url, r.status, await r.text());
}

async function atender(c, cuentaId, env) {
  const v = c.value || {};
  if (!v.id || !v.text || v.from?.id === cuentaId) return;      // ignora los comentarios propios
  const clave = buscar(v.text, Object.keys(PALABRAS));
  if (!clave) return;
  const d = PALABRAS[clave];
  if (d.reel && v.media?.id && d.reel !== v.media.id) return;     // palabra atada a un reel concreto
  const tk = await token(env);
  // DM privado (una vez por comentario, hasta 7 días después).
  await post(`${API}/${cuentaId}/messages`,
    { recipient: { comment_id: v.id }, message: { text: d.mensaje || `¡Aquí lo tienes! 👉 ${d.link}` } }, tk);
  // Respuesta pública al comentario.
  if (d.respuesta !== "")
    await post(`${API}/${v.id}/replies`, { message: d.respuesta || "¡Te lo envié al DM! 📩" }, tk);
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (req.method === "GET") {                                   // verificación del webhook de Meta
      const ok = url.searchParams.get("hub.mode") === "subscribe" &&
        url.searchParams.get("hub.verify_token") === env.VERIFY_TOKEN;
      return new Response(ok ? url.searchParams.get("hub.challenge") : "ok", { status: ok ? 200 : 403 });
    }
    const cuerpo = await req.text();
    if (!(await firmaValida(req, cuerpo, env))) return new Response("firma", { status: 401 });
    const datos = JSON.parse(cuerpo || "{}");
    const tareas = [];
    for (const e of datos.entry || [])
      for (const c of e.changes || [])
        if (c.field === "comments") tareas.push(atender(c, String(e.id), env));
    ctx.waitUntil(Promise.all(tareas));
    return new Response("ok");
  },

  // Cada semana renueva el token (dura 60 días) y lo guarda en KV.
  async scheduled(ev, env) {
    const r = await fetch(`https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=${await token(env)}`);
    const j = await r.json();
    if (j.access_token && env.KV) await env.KV.put("ig_token", j.access_token);
    else console.log("renovación", JSON.stringify(j));
  },
};
