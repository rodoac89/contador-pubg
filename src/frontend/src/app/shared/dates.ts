/** Fechas como las muestra la interfaz, en español de Chile. */

const dateTimeFormat = new Intl.DateTimeFormat('es-CL', {
  dateStyle: 'short',
  timeStyle: 'short',
});

const timeFormat = new Intl.DateTimeFormat('es-CL', {
  timeStyle: 'short',
});

const dayFormat = new Intl.DateTimeFormat('es-CL', {
  weekday: 'long',
  day: 'numeric',
  month: 'long',
  year: 'numeric',
});

/**
 * Fecha y hora corta.
 *
 * @param value Texto ISO u otra fecha que entienda `Date`.
 * @returns El texto formateado, o `value` si no se puede leer.
 */
export function formatDateTime(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return dateTimeFormat.format(date);
}

/**
 * Solo la hora.
 *
 * @param value Texto de fecha.
 * @returns La hora local, o `value` si no se puede leer.
 */
export function formatTime(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return timeFormat.format(date);
}

/**
 * Día completo, por ejemplo "lunes, 3 de junio de 2024".
 *
 * @param date Fecha ya validada.
 */
export function formatDay(date: Date): string {
  return dayFormat.format(date);
}
