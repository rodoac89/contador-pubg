/**
 * Rutas que el navegador puede llamar sin token.
 * Cualquier otro `/api/…` lleva `Authorization: Token …`.
 */

const PUBLIC_PREFIXES = [
  '/api/match/records',
  '/api/match/board',
  '/api/health',
  '/api/user/setup',
  '/api/user/register',
  '/api/user/login',
] as const;

/**
 * Dice si esa URL debe ir autenticada.
 *
 * @param url URL de la petición, normalmente relativa (`/api/...`).
 * @returns `false` fuera de `/api/` y en las rutas públicas de arriba.
 */
export function needsAuth(url: string): boolean {
  if (!url.startsWith('/api/')) {
    return false;
  }
  return !PUBLIC_PREFIXES.some((prefix) => url.startsWith(prefix));
}
