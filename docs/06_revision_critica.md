# Revisión crítica del código (prompt 8)

**Fecha:** 13/12/2026 · **Alcance:** `reservas/` completo (unas 1 500 líneas de Python y las plantillas), tras el prompt 5.
**Método:** lectura de todo el código y un script de comprobación sobre una base de datos temporal (no sobre la real).
Cada hallazgo indica si se **verificó** ejecutándolo o si sale **del análisis** (no reproducido).

En el prompt 8 no se cambió código. **Las correcciones se hicieron en el prompt 9**: ver la sección
[Estado tras el prompt 9](#estado-tras-el-prompt-9) al final.

## Resumen

| Id | Área | Gravedad | Hallazgo | Comprobado |
|---|---|---|---|---|
| S1 | Seguridad | **Alta** | Basta el email de otra persona para cancelar sus reservas | ✔ Verificado |
| S2 | Seguridad | Media | Reservar con un email ajeno cambia el nombre de esa persona y le gasta el cupo diario | ✔ Verificado |
| S3 | Seguridad | Media | Login de admin sin límite de intentos, contraseña por defecto y sesión sin caducidad | Análisis |
| S4 | Seguridad | Baja | Sin cabeceras de seguridad (clickjacking del panel) | ✔ Verificado |
| S5 | Seguridad | Baja | Sin límite de peticiones: una persona puede llenar todas las pistas con emails distintos | Análisis |
| E1 | Errores | Media | Reglas comprobadas fuera de la transacción (condiciones de carrera) | Análisis |
| E2 | Errores | Baja | La colisión de código se detecta leyendo el texto del error de SQLite | Análisis |
| E3 | Errores | Baja | «database is locked» acaba en un error 500 genérico | Análisis |
| E4 | Errores | Media | No hay registro (logs) de errores ni de acciones del admin | Análisis |
| M1–M6 | Mantenibilidad | Baja–Media | Módulo de 670 líneas, configuración en el código, migraciones a mano… | Análisis |
| X1 | Escalabilidad | Media | Los puntos de **todos** los jugadores se recalculan en cada visita a «Partidos» | Análisis |
| X2–X4 | Escalabilidad | Baja–Media | Consultas N+1, búsquedas sin índice, `SECRET_KEY` aleatoria con varios procesos | Análisis |

**Lo que está bien** (comprobado): todas las consultas SQL usan parámetros (`?`); Jinja escapa el HTML y no hay
ningún `|safe`; todos los formularios POST llevan token CSRF y se compara con `hmac.compare_digest`; el CSV
neutraliza fórmulas (`=`, `+`, `-`, `@`); los códigos de reserva se generan con `secrets`. También se probó una
redirección abierta tras el login (`siguiente=/\evil.example`): Werkzeug codifica la barra invertida
(`/%5Cevil.example`), así que **no** es explotable.

---

## 1. Seguridad

### S1 · Alta · Cancelar reservas ajenas conociendo solo el email ✔
`/mis-reservas` (`routes.py:107`) muestra las reservas de **cualquier** email que se escriba, con su código y un
botón «Cancelar» (`mis_reservas.html:40-47`). Como `/cancelar` solo pide código + email, quien sepa el email de
otra persona puede cancelarle las reservas. Lo mismo con «Salir del partido» (`routes.py:171`).

Comprobación: la víctima reserva; desde otra sesión se envía su email a `/mis-reservas`, se lee el código
`PR-…` y `/cancelar` responde `302` (cancelada).

**Contradice la documentación:** `04_limitaciones_y_analisis.md` decía que hacía falta «el email y el código»;
en la práctica basta el email. La IA no lo vio al diseñar «Mis reservas» en el prompt 1.

*Arreglo propuesto:* que «Mis reservas» pida también un código (o un enlace enviado por email) y no muestre
códigos; o un token de cancelación distinto del código público, que solo se ve al reservar.

### S2 · Media · Suplantación por email ✔
`registrar_jugador` (`servicios.py:448`) actualiza el nombre del jugador con el último usado. Reservar con el email
de otra persona le **cambia el nombre** en el ranking (comprobado: pasó a «Nombre Falso»), le suma puntos y le
gasta el cupo de 2 reservas al día (RN4), así que la víctima ya no puede reservar ese día.

*Arreglo:* verificar el email (código por correo) antes de dar por buena una reserva, o no sobrescribir el nombre.

### S3 · Media · Acceso de administración
- Sin límite de intentos en `/admin/login`: se puede probar contraseñas sin freno.
- Si no se define `ADMIN_PASSWORD`, se usa `admin123` sin ningún aviso (`__init__.py:16`).
- Una sola contraseña compartida: no se sabe **qué** administrador canceló una reserva o dio puntos.
- La sesión de admin no caduca mientras el navegador siga abierto.

*Arreglo:* negarse a arrancar (o avisar en el log) con la contraseña por defecto fuera de desarrollo, limitar
intentos por IP y caducar la sesión (`PERMANENT_SESSION_LIFETIME`).

### S4 · Baja · Cabeceras de seguridad ✔
Las respuestas no llevan `Content-Security-Policy` ni `X-Frame-Options`, y `SESSION_COOKIE_SAMESITE` es `None`
(valor por defecto de Flask). El panel se podría incrustar en otra web (*clickjacking*). La cookie tampoco es
`Secure`, aceptable mientras no haya HTTPS.

### S5 · Baja · Abuso por volumen
RN4 limita a 2 reservas por email y día, pero cambiar de email es gratis: un script puede ocupar todas las
pistas de dos semanas. No hay límite de peticiones ni CAPTCHA.

## 2. Gestión de errores

### E1 · Media · Condiciones de carrera (TOCTOU)
`crear_reserva` (`servicios.py:386`) comprueba RN4 (máximo diario) y RN8 (solapes) **antes** de abrir la
transacción. Dos peticiones simultáneas pueden pasar ambas la comprobación. Ya se aceptó para RN8 (D23, L10),
pero afecta también a RN4, al solape en `unirse_partido` y a la comprobación de puntos negativos de
`ajustar_puntos`. Las plazas del partido (D33) y el solape en la misma pista (clave primaria) sí están protegidos.

*Arreglo:* `BEGIN IMMEDIATE` al principio de cada operación de escritura, para que comprobación y escritura
vayan juntas.

### E2 · Baja · Detección frágil de errores de integridad
`insertar_reserva` (`servicios.py:362`) distingue una colisión de código buscando el texto `"reservas.codigo"`
en el mensaje de SQLite. Cualquier otro `IntegrityError` (por ejemplo, un `CHECK` de duración) se muestra como
«esa franja acaba de ser reservada», lo que oculta el fallo real.

### E3 · Baja · Base de datos bloqueada
No se captura `sqlite3.OperationalError`: con escrituras simultáneas, al pasar el tiempo de espera (5 s) el usuario
ve un 500 genérico. No se activa el modo `WAL`, que reduce estos bloqueos.

### E4 · Media · Sin registro de actividad
Aparte de un `logger.info` en `demo.py`, la app no registra nada: ni los errores 500 con su contexto, ni quién
cancela o da puntos. Si algo falla en producción no queda rastro para investigarlo.

### Otros detalles
- `/mis-reservas` acepta cualquier texto como email sin validarlo (solo devuelve una lista vacía).
- La hora es local y sin zona horaria (`utils.ahora`). En un servidor en UTC las reservas se desplazarían una o dos horas.

## 3. Mantenibilidad

- **M1** · `servicios.py` tiene 672 líneas y mezcla reservas, partidos, jugadores y puntos, estadísticas y CSV.
  Convendría dividirlo en módulos (`reservas`, `partidos`, `jugadores`, `informes`).
- **M2** · La configuración del club (pistas, horario, niveles, puntos por hora) son constantes en el código:
  cambiar el horario exige programar y desplegar.
- **M3** · Las migraciones (`db.init_db`) deciden qué hacer mirando qué columnas existen. Con una cuarta versión
  del esquema será difícil de seguir; lo normal sería una migración numerada por versión (o una herramienta como Alembic).
- **M4** · Hay SQL montado con f-strings (`_SQL_APUNTADOS`, `_SQL_PUNTOS + filtro`). Hoy es seguro porque solo
  se concatenan constantes, pero es un patrón que invita a errores de inyección en cambios futuros.
- **M5** · `ReservaError` se usa también para errores de jugadores y puntos, y las rutas trabajan con filas
  `sqlite3.Row` sin un modelo de datos. Para evitar un import circular hay un `import` dentro de una función
  (`_patron_like`).
- **M6** · Las 62 pruebas están en un solo archivo y no cubren S1, S2 ni la concurrencia. No hay linter ni formateador.

## 4. Escalabilidad

- **X1** · Media · `puntos_por_email` (`servicios.py:511`) calcula los puntos de **todos** los jugadores
  recorriendo todo el historial de reservas, en cada visita a `/partidos`, a cada partido y a cada confirmación
  de un partido abierto. El coste crece con el historial aunque solo haga falta el nivel de 4 personas.
  *Arreglo:* calcular solo los emails implicados o guardar los puntos acumulados.
- **X2** · `partidos_abiertos` hace una consulta de participantes por partido (problema N+1) y filtra el nivel
  en Python después de cargarlo todo.
- **X3** · Las búsquedas usan `normalizar(columna) LIKE '%…%'`: no puede usar índices y ejecuta una función
  Python por fila. Una columna normalizada e indexada lo resolvería.
- **X4** · Despliegue: `python main.py` usa el servidor de desarrollo de Flask (un solo proceso). Con varios
  procesos (gunicorn, waitress) cada uno generaría una `SECRET_KEY` aleatoria distinta y fallarían las sesiones
  y el CSRF; hay que fijar `SECRET_KEY`. SQLite admite un solo escritor a la vez: vale para un club, no para
  muchos clubes.

## Estado tras el prompt 9

| Id | Estado | Qué se hizo | Prueba |
|---|---|---|---|
| S1 | ✔ Corregido | **Clave de jugador** (`XXXX-XXXX`, se guarda solo su hash SHA-256): se muestra una vez al darse de alta. «Mis reservas», cancelar y salir de un partido la exigen; el navegador la recuerda tras usarla. Mismo mensaje si el email no existe o la clave falla. | `test_seguridad.py::test_s1_*` |
| S2 | ✔ Corregido | Reservar o apuntarse con el email de un jugador existente exige su clave, así que ya no se le cambia el nombre ni se le gasta el cupo. Los jugadores antiguos sin clave no pueden ser suplantados: la pide el admin. | `test_s2_*` |
| S3 | ◐ Casi todo | Límite de 5 contraseñas fallidas por IP cada 15 min; la sesión se vacía al entrar y caduca tras 60 min sin uso; aviso en el panel y en el log con la contraseña por defecto, y `--produccion` no arranca con ella. **Pendiente:** sigue habiendo una sola contraseña compartida (el log guarda la IP, no la persona); haría falta un usuario por administrador. | `test_s3_*` |
| S4 | ✔ Corregido | Cabeceras CSP (`script-src 'self'`, `frame-ancestors 'none'`), `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`; cookie `SameSite=Lax` y `Secure` opcional (`COOKIE_SEGURA=1`). Se sacó todo el JavaScript en línea a `static/app.js`. Se permiten estilos en línea (barras del gráfico). | `test_s4_*` |
| S5 | ◐ Mitigado | Máximo 20 reservas o altas en partidos por IP y hora, y 10 claves fallidas cada 15 min. **Pendiente:** el límite está en memoria (vale para un proceso; con varios servidores haría falta Redis) y quien use muchas IPs lo esquiva. Sin verificar emails, alguien puede registrar primero un email ajeno. | `test_s5_*` |
| S6 | ✔ Corregido (nuevo) | **Encontrado al corregir S4:** los avisos `onsubmit="return confirm('…{{ j.nombre }}…')"` permitían inyectar JavaScript con un nombre como `x');alert(1);//`, porque el navegador convierte `&#39;` en `'` antes de ejecutar el código. Se comprobó con el código antiguo. Ahora el texto va en `data-confirmar` y lo lee `app.js`. | `test_s6_*` |
| E1 | ✔ Corregido | Toda escritura va en `transaccion(db)` (`BEGIN IMMEDIATE`, conexión en autocommit): reservar, cancelar, apuntarse, salir, ajustar puntos. Las comprobaciones de RN4, RN8, plazas y puntos negativos van dentro. | `test_e1_*` (falla si se quita `IMMEDIATE`) |
| E2 | ✔ Corregido | El código libre y la franja libre se comprueban dentro de la transacción; un `IntegrityError` ya no se disfraza de «franja ocupada». | `test_e2_*` |
| E3 | ✔ Corregido | Modo WAL, espera de 10 s y página 503 «Servicio ocupado» si la base de datos sigue bloqueada. | `test_e3_*` |
| E4 | ✔ Corregido | `reservas/registro.py`: errores 500 con traza y auditoría (reservas, cancelaciones, altas, acciones del admin, intentos fallidos, límites) en consola y en `instance/app.log` (rotativo). Nunca se registran claves ni contraseñas. | `test_e4_*` |
| Otros | ✔ | «Mis reservas» valida el email. La hora es la del club (`ZONA_HORARIA`, `Europe/Madrid`, con el paquete `tzdata` en Windows). | `test_mis_reservas_valida_el_email`, `test_la_hora_es_la_del_club` |
| M1 | ✔ | `servicios.py` dividido en el paquete `servicios/` (comun, reservas, partidos, jugadores, informes). | Todas |
| M2 | ✔ | Pistas, horario, plazos, puntos y niveles en `reservas/club.toml`, validado al arrancar. Las duraciones (60/90) siguen fijas porque las impone el esquema. | `test_m2_*` |
| M3 | ✔ | Migraciones numeradas (`MIGRACIONES` en `db.py`), cada una en su transacción; versión 4 del esquema. | `test_m3_*` y las de migración |
| M4 | ✔ | SQL sin f-strings: vista `reservas_con_apuntados` y consulta de puntos fija con filtros por parámetros. | — |
| M5 | ◐ | Errores por tipo (`ErrorNegocio` → `ReservaError`, `PartidoError`, `JugadorError`, `IdentidadError`) y sin import circular. **Pendiente:** las rutas siguen trabajando con filas `sqlite3.Row`, sin clases de modelo. | — |
| M6 | ✔ | Pruebas en 7 archivos por tema (62 → 103) y `ruff` configurado en `pyproject.toml` (sin avisos). | — |
| X1 | ✔ | `puntos_de()` calcula solo los jugadores de los partidos que se muestran. | `test_x1_*` |
| X2 | ✔ | `partidos_abiertos` hace siempre 3 consultas, haya los partidos que haya. | `test_x1_x2_*` |
| X3 | ◐ | Columna `busqueda` ya normalizada al guardar: no se llama a Python por fila. **Pendiente:** `LIKE '%…%'` sigue recorriendo la tabla; para mucho volumen haría falta FTS5. | `test_x3_*` |
| X4 | ✔ | `SECRET_KEY` guardada en `instance/secret_key`; `python main.py --produccion` usa waitress (multihilo, un proceso: compatible con SQLite y con el límite en memoria). | `test_x4_*` |

## Prioridad recomendada (prompt 8)

1. **S1** (cancelar reservas ajenas): es el único fallo grave y se arregla sin cambiar la arquitectura.
2. **E1**: `BEGIN IMMEDIATE` en las operaciones de escritura.
3. **S3 + E4**: endurecer el login de admin y añadir logs.
4. **X1**: puntos solo de los jugadores implicados.
5. El resto (S2 y S5 necesitan verificar emails, que es un cambio de diseño) queda como limitación documentada.
