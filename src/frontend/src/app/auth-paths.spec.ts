import { needsAuth } from './auth-paths';

describe('rutas que piden token', () => {
  it('deja públicas la tabla, el tablero, el health y el alta de la cuenta', () => {
    expect(needsAuth('/api/match/records/')).toBe(false);
    expect(needsAuth('/api/match/records/Flex%20Clan/')).toBe(false);
    expect(needsAuth('/api/match/board/')).toBe(false);
    expect(needsAuth('/api/health/')).toBe(false);
    expect(needsAuth('/api/user/setup/')).toBe(false);
    expect(needsAuth('/api/user/register/')).toBe(false);
    expect(needsAuth('/api/user/login/')).toBe(false);
    expect(needsAuth('/assets/logo.webp')).toBe(false);
  });

  it('pide token para cargar, administrar y cerrar sesión', () => {
    expect(needsAuth('/api/match/load/')).toBe(true);
    expect(needsAuth('/api/match/')).toBe(true);
    expect(needsAuth('/api/match/11111111-1111-1111-1111-111111111111/')).toBe(true);
    expect(needsAuth('/api/user/logout/')).toBe(true);
    expect(needsAuth('/api/user/data/')).toBe(true);
    expect(needsAuth('/api/player/all/')).toBe(true);
  });
});
