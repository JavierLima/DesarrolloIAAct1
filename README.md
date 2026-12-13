# Club Pádel Ribera: sistema de reservas

Aplicación web en **Python + Flask + SQLite** para reservar pistas de pádel en un club ficticio.
Proyecto de la *Actividad 1: Desarrollo de aplicaciones con asistentes de programación basados en IA*.
Todo el código lo ha generado un asistente de IA (Claude Code) a partir de las instrucciones del alumno.

## Funcionalidades

- Cuadrícula de disponibilidad (3 pistas × medias horas, de 9:00 a 22:00) con navegación por días.
- Reserva sin registro, de **60 o 90 minutos**: se indican nombre, email y teléfono y se recibe un código (`PR-XXXXXX`).
- **Clave de jugador**: la primera reserva con un email muestra una clave (`XXXX-XXXX`) que protege ese email.
  Sin ella nadie puede consultar, cancelar ni reservar en nombre de otra persona.
- «Mis reservas»: consulta de las próximas reservas con el email y la clave de jugador.
- Cancelación con código, email y clave (hasta 2 h antes).
- Panel de administración con contraseña: reservas por día, estadísticas, **gráfico de ocupación semanal**,
  **buscador** por nombre o email (sin distinguir tildes ni mayúsculas), **exportación a CSV** y cancelación.
- Reglas: sin solapes en una pista (también garantizado por la base de datos), sin reservas en el pasado ni después
  del cierre, una persona no puede estar en dos pistas a la vez, como máximo 14 días de antelación y
  2 reservas por email y día.
- **Partidos abiertos**: al reservar se puede indicar que se buscan jugadores; otros se apuntan (hasta 4) y la lista
  se puede **filtrar por nivel**.
- **Puntos y niveles por jugador**: 10 puntos por hora jugada; niveles Iniciación (0), Intermedio (100),
  Avanzado (250) y Experto (500). Cada jugador ve su nivel en «Mis reservas». En el panel, la página **Jugadores**
  permite asignar puntos a mano (también a jugadores nuevos) y subir de nivel con un botón.
- **Datos de demostración**: la app arranca con unas 370 reservas ficticias, con partidos abiertos y jugadores de
  distintos niveles.

## Ejecutar en local

Requisitos: Python 3.12 o superior.

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate      Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Abre <http://127.0.0.1:5000>. La base de datos se crea sola en `instance/reservas.sqlite3` y, si está vacía,
se rellena con datos de demostración.

- Panel de administración: <http://127.0.0.1:5000/admin> (contraseña `admin123`; la app avisa mientras no la cambies).
- Para probar «Mis reservas» y la cancelación, usa el email `demo@example.com` con la clave `DEMO-2026`.
- Si un jugador pierde su clave (o es anterior a las claves), el admin le genera una nueva en **Panel → Jugadores**.
- Configuración del club (pistas, horario, plazos, niveles): `reservas/club.toml`.
- Registro de actividad y errores: `instance/app.log`.
- Para regenerar los datos de demostración: `flask --app main demo --reiniciar`. Solo borra las reservas de
  demostración (`@example.com`); las reales se conservan.

### Publicar la aplicación

```bash
set ADMIN_PASSWORD=una-contraseña-segura        # Linux/macOS: export ADMIN_PASSWORD=...
python main.py --produccion                     # servidor waitress en http://127.0.0.1:5000
```

En modo producción la app no arranca con la contraseña por defecto. Si se sirve con HTTPS, define `COOKIE_SEGURA=1`.

### Variables de entorno (opcionales)

| Variable | Por defecto | Uso |
|---|---|---|
| `ADMIN_PASSWORD` | `admin123` | Contraseña del panel `/admin` (cámbiala si despliegas la app) |
| `SECRET_KEY` | aleatoria, guardada en `instance/secret_key` | Clave de firma de la sesión |
| `ADMIN_SESION_MINUTOS` | `60` | Minutos sin actividad tras los que caduca la sesión de admin |
| `ZONA_HORARIA` | `Europe/Madrid` | Zona horaria del club (no depende de la del servidor) |
| `COOKIE_SEGURA` | desactivado | Pon `1` si la app se sirve con HTTPS |
| `HOST` | `127.0.0.1` | Interfaz en la que escucha el modo `--produccion` |
| `CLUB_CONFIG` | `reservas/club.toml` | Otro archivo de configuración del club |
| `PORT` | `5000` | Puerto del servidor |
| `FLASK_DEBUG` | desactivado | Pon `1` para activar el modo depuración |
| `DATOS_DEMO` | `1` | Pon `0` para que la app arranque vacía |

## Pruebas

```bash
pytest
pip install -r requirements-dev.txt && ruff check .     # linter
```

103 pruebas, repartidas por temas en `tests/`: reglas de negocio (solapes, duraciones, plazos), partidos abiertos,
puntos y niveles, panel de administración, datos de demostración, migraciones, seguridad (claves de jugador,
límites de intentos, cabeceras, XSS) y robustez (concurrencia, base de datos ocupada, registro, escalabilidad).

## Estructura

```
main.py                  Punto de entrada (desarrollo o --produccion)
reservas/
  __init__.py            Fábrica de la aplicación y páginas de error
  club.toml              Configuración del club
  db.py                  Conexión y migraciones numeradas del esquema
  demo.py                Datos de demostración y comando `flask demo`
  servicios/             Lógica de negocio, sin Flask:
    comun.py               configuración, errores, tiempo, validación y transacciones
    reservas.py            disponibilidad, reservas y cancelaciones
    partidos.py            partidos abiertos
    jugadores.py           claves de jugador, puntos y niveles
    informes.py            estadísticas y CSV
  routes.py              Rutas públicas y de administración
  seguridad.py           CSRF, acceso al panel, límites de intentos, cabeceras y claves en la sesión
  registro.py            Logs de errores y de auditoría
  utils.py               Hora del club, fechas en español y filtros de plantilla
  templates/             Plantillas Jinja2
  static/                Estilos y JavaScript (sin scripts en línea)
tests/                   Pruebas con pytest, por temas
docs/                    Definición del proyecto y registro de interacciones con la IA
```
