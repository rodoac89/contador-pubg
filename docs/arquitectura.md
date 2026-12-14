# Arquitectura

El contador tiene dos procesos. Angular pinta las pantallas y habla con Django solo por `/api`. Django guarda SQLite y, cuando alguien carga partidas, llama a `https://api.pubg.com`.

## Capas

| Capa | Dónde | Qué hace |
| --- | --- | --- |
| Pantallas | `src/frontend/src/app` | Tabla, historial, tablero y administración |
| HTTP | `src/backend/api` | Traduce la petición al caso de uso y arma el JSON |
| Dominio | `src/backend/apps/core` | Puntaje, jugadores, partidas y guardado |
| PUBG | `src/backend/apps/pubg` | HTTP hacia PUBG y los nombres de mapas y muertes |

Las vistas no calculan puntos y el cliente de PUBG no toca la base. El puntaje está en un solo lugar: `apps/core/scoring.py`.

## Carga de una partida

1. La administración manda `POST /api/match/load/` con `{"player_name": "..."}`. `?bulk=true` (o `1`) pide el lote; sin eso, solo la custom más reciente.
2. `LoadMatchView` exige token de una cuenta `is_staff`.
3. `save_match` pide el dict al gateway. El gateway usa un cliente HTTP cacheado, creado la primera vez, con `PUBG_API_KEY`.
4. El cliente busca el jugador, recorre su historial de más nuevo a más viejo y se queda con las partidas `isCustomMatch`. El lote se corta en 14 custom.
5. Todo el lote se guarda en una transacción. Si una partida viene mal, no queda ninguna de ese intento.
6. Una partida ya descartada no se actualiza ni se revive. Una vigente se actualiza (mapa, fecha y filas) y conserva el calentamiento y el torneo.

## Puntaje

`points_for` suma 1 por baja, 1 si el puesto es 1 y resta 1 si `death_type` es `byzone`.

- `get_matches_record` arma la portada. Filtra `training=False` y `discarded=False`.
- `get_player_matches` arma el historial. Incluye calentamiento y omite descartadas.
- `get_match_boards` arma el tablero, una tabla por partida vigente, también las de calentamiento.

## Qué es público

Sin token: `GET /api/match/records/`, `GET /api/match/records/<jugador>/`, `GET /api/match/board/` y `GET /api/health/`. También el alta y el login (`/api/user/setup/`, `register/`, `login/`).

Con token de administración: cargar, listar, ver, marcar calentamiento y descartar partidas, y cerrar sesión.

El navegador guarda el token en `localStorage` y el interceptor lo adjunta solo en las rutas que lo piden. Un 401 en esas rutas borra la sesión y vuelve a `/admin/entrar`.

## Modelo

- `Player`: el nick es la clave primaria.
- `Match`: UUID de PUBG, mapa, fecha, calentamiento y descarte lógico.
- `MatchRecord`: bajas, asistencias, daño, supervivencia, puesto y tipo de muerte.
- `Tournament`: queda en el modelo por si una partida ya apunta a uno. La interfaz no lo crea. Reimportar una partida no le saca el torneo.

## Frontend

Las pantallas leen JSON y lo validan antes de pintarlo (`player-record.ts`, `shared/json-fields.ts`). Fechas y textos de campos no se repiten en cada componente. Agrupar el tablero por día está en `matches/group-by-day.ts` y no depende de Angular, así se puede probar solo.

## Cómo estaba repartido el código

Antes, `apps/core/utils.py` mezclaba login, jugadores, partidas, puntaje y el guardado desde PUBG. `apps/pubg/gateway.py` mezclaba el catálogo de mapas, el cliente HTTP, un singleton y una función de impresión que no se usaba. En el frontend, cada pantalla tenía su copia de “lee este campo” y de “formatea esta fecha”.

Ahora:

```text
apps/core/scoring.py       puntos
apps/core/coercion.py      int/float tolerantes
apps/core/players.py       CRUD de jugadores
apps/core/matches.py       buscar y descartar
apps/core/standings.py     tabla, tablero e historial
apps/core/persistence.py   guardar lo que vino de PUBG
apps/pubg/client.py        HTTP
apps/pubg/catalogs.py      mapas y causas de muerte
apps/pubg/gateway.py       el dict que entiende el contador
api/match/presentation.py  JSON de las vistas
```

Se eliminó código que nadie llamaba: login por sesión de Django, serializadores sin uso, borrado físico de partidas, un actualizador de puntaje distinto al real, la impresión de consola y la búsqueda de la custom compartida entre varios nicks. El parámetro `order_by` del cliente no hacía nada: la API ya entrega el historial de más nuevo a más viejo.

## Pendiente, a propósito

- El healthcheck dice `database: connected` sin abrir la base. Docker solo mira el 200.
- `GET /api/player/all/` usa la palabra `all` como “todos”. Un nick que sea exactamente `all` no se puede leer como un jugador.
- `totalPoints` del recurso de jugadores siempre es 0. El puntaje real está en `/api/match/records/`.
- Los errores de `/api/player/` siguen en inglés. El resto de la API está en español.
- `create_player` traga cualquier excepción y la API responde 400.
- `dj-rest-auth` está instalado y no tiene rutas. La sesión es el token de Django REST framework.
- La clave secreta de Django tiene un valor por defecto en el código. En un servidor público hay que definir `SECRET_KEY`.
- `CORS_ORIGIN_ALLOW_ALL` está prendido. En el compose el navegador habla con el mismo origen; el flag abierto no hace falta ahí.
- El workflow que publica imágenes escucha la rama `main`. Este repositorio usa `master` y `dev`.
