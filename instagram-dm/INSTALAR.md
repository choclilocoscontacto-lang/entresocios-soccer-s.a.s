# Instalar el DM automático (una sola vez)

## A. Instagram (celular)
1. Configuración → Tipo de cuenta → **profesional** (creador o empresa).
2. Configuración → Mensajes → Herramientas conectadas → activar **"Permitir acceso a los mensajes"**.

## B. Meta (developers.facebook.com, con tu Facebook)
1. Mis apps → **Crear app** → tipo **Empresa** (u "Otro" → Empresa).
2. Agregar producto **Instagram** → "Configuración de la API con inicio de sesión de Instagram".
3. **Agregar cuenta** → tu Instagram → **Generar token** → cópialo (es secreto, no lo pegues en el chat).
4. Configuración de la app → Básica → copia la **Clave secreta de la app**.
5. Avisar a Claude: él te da la URL del webhook. En "Configurar webhooks":
   URL = la que te da Claude · Token de verificación = `reels-comenta-7f3k9` · suscribir **comments**.
   (La app puede quedar en modo desarrollo: funciona con tu propia cuenta.)

## C. Cloudflare (gratis)
En la terminal, dentro de `instagram-dm`:
```
npx wrangler login
npx wrangler secret put IG_TOKEN      (pega el token de B3)
npx wrangler secret put APP_SECRET    (pega la clave de B4)
```
Claude hace el resto (KV para renovar el token, `npx wrangler deploy`).
