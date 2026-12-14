/**
 * Lee el valor de un input a partir del evento.
 *
 * @param event Evento `input` o `change`.
 * @returns El texto del input, o cadena vacía si el blanco no es un input.
 */
export function readInput(event: Event): string {
  const input = event.target;
  return input instanceof HTMLInputElement ? input.value : '';
}
