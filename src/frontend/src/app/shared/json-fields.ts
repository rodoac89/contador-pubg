/**
 * Lectura estricta de campos JSON.
 *
 * Si el tipo no coincide, se lanza. La pantalla muestra el error de carga
 * en vez de armar una tabla con huecos.
 */

/** Lee un texto. Lanza si el campo no es string. */
export function textField(row: Record<string, unknown>, key: string): string {
  const value = row[key];
  if (typeof value !== 'string') {
    throw new Error(`Campo ${key} inválido`);
  }
  return value;
}

/** Lee un número finito. Lanza si falta, no es número o es NaN/Infinity. */
export function numberField(row: Record<string, unknown>, key: string): number {
  const value = row[key];
  if (typeof value !== 'number' || !Number.isFinite(value)) {
    throw new Error(`Campo ${key} inválido`);
  }
  return value;
}

/** Lee un booleano. Lanza si el campo no es `true` o `false`. */
export function booleanField(row: Record<string, unknown>, key: string): boolean {
  const value = row[key];
  if (typeof value !== 'boolean') {
    throw new Error(`Campo ${key} inválido`);
  }
  return value;
}

/**
 * Verdadero solo cuando el valor es el booleano `true`.
 * El resto cuenta como falso y no lanza: así lee el listado de administración.
 */
export function trueFlag(row: Record<string, unknown>, key: string): boolean {
  return row[key] === true;
}
