# Contador PUBG

Aplicación para llevar el puntaje de partidas custom de PUBG entre amigos. Trae las partidas desde la [API de PUBG](https://developer.pubg.com/), las guarda y muestra una tabla de posiciones, el historial de cada jugador y un tablero partida por partida.

La cuenta de administración se crea una sola vez. Desde ahí se cargan partidas, se marcan las de calentamiento (no suman en la tabla) y se descartan las que no deberían contar. Una partida descartada no vuelve a aparecer aunque se repita la carga.

## Puntaje

Las reglas están fijas en el código (`src/backend/apps/core/scoring.py`):

- 1 punto por baja
- 1 punto si el puesto es 1
- −1 punto si la muerte es por la zona (`byzone`)

El daño se muestra sumado y no da puntos. La tabla de la portada deja afuera el calentamiento y las partidas descartadas. El historial de un jugador incluye el calentamiento.

## Arranque con Docker

Desde la raíz del repositorio:

```bash
docker compose up --build
```

La aplicación queda en `http://localhost:4200/`.

Para cargar partidas hace falta la clave del portal de PUBG. Va en `docker-compose.yml`:

```yaml
PUBG_API_KEY: "tu-clave"
```

Nginx publica el puerto 80 del contenedor del frontend (mapeado a 4200) y reenvía `/api` al backend. El backend no tiene red propia: usa la del frontend. Si cambias uno, vuelve a crear los dos:

```bash
docker compose up --build -d
```

La base es SQLite, en el volumen `contador-data`, archivo `/data/db.sqlite3` dentro del backend. Recrear los contenedores no borra las partidas. El primer arranque aplica las migraciones.

`zimaos/container-compose.yml` es el compose de CasaOS y usa las imágenes ya publicadas.

## Administración

Entra en `http://localhost:4200/admin`. La primera cuenta que se registra queda como administración y el registro se cierra. Con la sesión iniciada, **Ver partidas** permite marcar calentamiento o quitar una partida inválida.

## Desarrollo

El backend es Django y el frontend es Angular 22. Hay más detalle de cómo se reparte el código en [docs/arquitectura.md](docs/arquitectura.md).

Backend:

```bash
cd src/backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Frontend, en otra terminal:

```bash
cd src/frontend
npm install
npm start
```

`npm start` abre `http://localhost:4200/` y reenvía `/api` a `http://127.0.0.1:8000`. Node tiene que ser `^22.22.3`, `^24.15.0` o `>=26`.

## Tests y build

```bash
cd src/backend
python manage.py test
```

```bash
cd src/frontend
npm test
npm run build
```

`python manage.py test` sin argumentos descubre los tests porque `apps` es un paquete (tiene `__init__.py`).

## Estructura

```text
src/backend/          Django. La API vive en /api/
  cpoints/            Ajustes, WSGI y rutas del proyecto
  api/                Vistas HTTP: partidas, jugadores, cuenta, health
  apps/core/          Modelos, puntaje, persistencia y tablas
  apps/pubg/          Cliente de la API de PUBG y nombres de mapas
src/frontend/         Angular. Pantallas públicas y de administración
docs/arquitectura.md  Cómo viaja una carga y dónde está cada regla
docker-compose.yml    Levanta frontend y backend juntos
```

`master` es la versión de trabajo y `dev` es la rama de desarrollo.
