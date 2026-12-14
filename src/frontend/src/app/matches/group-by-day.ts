/**
 * Agrupa partidas por día local, sin reordenarlas.
 * La API ya las manda de la más reciente a la más antigua, y el día aparece
 * la primera vez que se ve una partida de esa fecha.
 */

import { formatDay } from '../shared/dates';

export interface MatchDay<T> {
  key: string;
  label: string;
  matches: T[];
}

/**
 * Arma los grupos del tablero.
 *
 * @param matches Partidas en el orden que hay que conservar.
 * @returns Un grupo por día. Una fecha ilegible queda en su propio grupo,
 *   con el texto original como clave y como etiqueta.
 */
export function groupByDate<T extends { createdAt: string }>(matches: readonly T[]): MatchDay<T>[] {
  const groups: MatchDay<T>[] = [];
  const byDay = new Map<string, MatchDay<T>>();
  for (const match of matches) {
    const date = new Date(match.createdAt);
    const valid = !Number.isNaN(date.getTime());
    const key = valid ? localDayKey(date) : match.createdAt;
    let group = byDay.get(key);
    if (!group) {
      group = {
        key,
        label: valid ? formatDay(date) : match.createdAt,
        matches: [],
      };
      byDay.set(key, group);
      groups.push(group);
    }
    group.matches.push(match);
  }
  return groups;
}

/** `YYYY-MM-DD` en la zona horaria del navegador. */
function localDayKey(date: Date): string {
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${date.getFullYear()}-${month}-${day}`;
}
