import { formatDateTime, formatDay, formatTime } from './dates';

describe('fechas', () => {
  const value = '2024-06-03T18:30:00';
  const date = new Date(value);

  it('formatea con el locale de Chile', () => {
    expect(formatDateTime(value)).toBe(
      new Intl.DateTimeFormat('es-CL', { dateStyle: 'short', timeStyle: 'short' }).format(date),
    );
    expect(formatTime(value)).toBe(new Intl.DateTimeFormat('es-CL', { timeStyle: 'short' }).format(date));
    expect(formatDay(date)).toBe(
      new Intl.DateTimeFormat('es-CL', {
        weekday: 'long',
        day: 'numeric',
        month: 'long',
        year: 'numeric',
      }).format(date),
    );
  });

  it('devuelve el texto original si la fecha no se puede leer', () => {
    expect(formatDateTime('no-es-fecha')).toBe('no-es-fecha');
    expect(formatTime('no-es-fecha')).toBe('no-es-fecha');
  });
});
