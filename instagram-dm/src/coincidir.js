// Coincidencia tolerante a errores: "futbol", "fútbol", "fubol", "FUTBOOOL", "quiero futbol"...

export function normalizar(t) {
  return t
    .toLowerCase()
    .normalize("NFD").replace(/[̀-ͯ]/g, "")   // tildes
    .replace(/[^a-zñ\s]/g, " ")                          // emojis, signos
    .replace(/(.)\1+/g, "$1");                           // letras repetidas
}

// Errores de sonido típicos del español: b/v, s/z/c, ll/y, h muda, qu/k, g/j.
export function fonetica(p) {
  return p
    .replace(/gu(?=[ei])/g, "g").replace(/ll/g, "y").replace(/qu/g, "k").replace(/c(?=[ei])/g, "s")
    .replace(/c/g, "k").replace(/z/g, "s").replace(/v/g, "b").replace(/w/g, "u")
    .replace(/g(?=[ei])/g, "j").replace(/x/g, "s").replace(/h/g, "");
}

// Damerau-Levenshtein (letras cambiadas de lugar cuentan como 1 error).
function distancia(a, b) {
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++)
    for (let j = 1; j <= b.length; j++) {
      const c = a[i - 1] === b[j - 1] ? 0 : 1;
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + c);
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1])
        d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1);
    }
  return d[a.length][b.length];
}

const tolerancia = (n) => (n <= 3 ? 0 : n <= 6 ? 1 : 2);

// Devuelve la palabra clave encontrada en el comentario, o null.
export function buscar(comentario, claves) {
  const sueltas = normalizar(comentario).split(/\s+/).filter(Boolean);
  const palabras = [...sueltas, ...sueltas.slice(1).map((p, i) => sueltas[i] + p)];  // "fut bol"
  for (const clave of claves) {
    const k = fonetica(normalizar(clave).trim());
    const tol = tolerancia(k.length);
    for (const p of palabras) {
      const f = fonetica(p);
      if (f === k || distancia(f, k) <= tol) return clave;
    }
  }
  return null;
}
