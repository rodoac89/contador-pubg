# Contador

Tabla pública de posiciones del torneo custom de PUBG. Hecha con Angular 22.

El panorama del proyecto, el puntaje y cómo se levanta con Docker están en el [README de la raíz](../../README.md).

## Requisitos

- Node.js `^22.22.3`, `^24.15.0` o `>=26`
- El backend en `http://127.0.0.1:8000`

## Desarrollo

Desde esta carpeta (`src/frontend`):

```bash
npm install
npm start
```

La app queda en `http://localhost:4200/` y lee `/api/match/records/`. En local, el servidor de desarrollo reenvía `/api` a `http://127.0.0.1:8000`.

## Tests y build

```bash
npm test
npm run build
```

`npm test` corre las funciones puras (fechas, agrupación por día, validación del JSON y rutas que piden token) con el runner de Angular. No abre un navegador.
