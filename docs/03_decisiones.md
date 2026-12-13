# Decisiones tomadas y cambios solicitados

Cada decisión indica **quién la tomó**: el alumno (A) o el asistente (IA). Las decisiones que tomó la IA por su
cuenta tienen la casilla «¿Validada?» para que el alumno confirme si está de acuerdo o pida un cambio. Esto forma
parte del análisis crítico: un prompt poco detallado deja muchas decisiones en manos de la IA.

**13/12/2026:** el alumno probó la app a mano y **validó todas las decisiones de la IA** (D3–D48), sin pedir cambios.
Las justificaciones de las decisiones del alumno que estaban *(rellenar)* (D1, D2, D12, D21 y D25) las redactó la IA
a petición del alumno (prompt 11), a partir del registro de la conversación.

| # | Prompt | Decisión | Quién | Justificación | ¿Validada? |
|---|---|---|---|---|---|
| D1 | 1 | Hacer una **app de reservas** | A | Tiene más reglas de negocio que comprobar (franjas, solapes, plazos) que un gestor de tareas, y no depende de una API externa como el visualizador. Eso da más ocasiones de comprobar si la IA acierta. | ✔ |
| D2 | 1 | Usar **Python + Flask** | A | Ligero, se integra con PyCharm y permite entregar un `requirements.txt` sencillo. Era además la opción recomendada por la IA. | ✔ |
| D3 | 1 | Servicio ficticio: **club de pádel** con 3 pistas y franjas de 1 h (9:00–22:00) | IA | Dominio fácil de entender, con reglas claras (solapes, horarios) que dan juego para validar. | ✔ |
| D4 | 1 | **SQLite** con el módulo `sqlite3`, sin ORM | IA | El enunciado pide una base de datos local. Así se evita añadir dependencias y el esquema queda visible en `db.py`. | ✔ |
| D5 | 1 | Reservas **sin registro de usuario**: se identifican con email + código `PR-XXXXXX` | IA | Más sencillo para un prototipo. El código aleatorio evita que alguien adivine reservas ajenas. | ✔ |
| D6 | 1 | **Índice único parcial** `(pista, fecha, hora) WHERE estado='activa'` | IA | Impide la doble reserva incluso si llegan dos peticiones a la vez, y permite reservar de nuevo una franja cancelada. | ✔ |
| D7 | 1 | Reglas de negocio: máximo 14 días de antelación, 2 reservas por email y día, cancelación hasta 2 h antes | IA | Valores habituales en clubes reales; están definidos como constantes en `servicios.py` para cambiarlos fácilmente. | ✔ |
| D8 | 1 | Protección CSRF propia en lugar de usar Flask-WTF | IA | Son unas pocas líneas y evitan una dependencia más. | ✔ |
| D9 | 1 | Lógica de negocio separada de las rutas (`servicios.py`) y la hora actual inyectable | IA | Permite probar las reglas con una fecha fija, de modo que las pruebas no dependen del día en que se ejecutan. | ✔ |
| D10 | 1 | Panel de administración con una única contraseña (variable `ADMIN_PASSWORD`) | IA | Suficiente para un prototipo; no hace falta una gestión de usuarios completa. | ✔ |
| D11 | 2 | Documentar el proceso en Markdown dentro de `docs/` y generar el PDF al final | A + IA | Queda versionado junto al código, y el asistente puede actualizarlo en cada prompt. | ✔ |
| D12 | 3 | Hacer las cuatro mejoras propuestas por la IA | A | Eran las sugerencias de la IA y cubrían cosas distintas: que la app no arranque vacía (demo), utilidad para el club (buscador, CSV, gráfico) y una regla nueva que obliga a cambiar el modelo de datos (90 min). | ✔ |
| D13 | 3 | Cuadrícula de **medias horas** para encajar las reservas de 90 min | IA | Con franjas de 1 h no se puede representar 1,5 h. Las medias horas permiten 60 y 90 min empezando en punto o y media. | ✔ |
| D14 | 3 | Tabla `ocupaciones` (una fila por media hora) en lugar del índice único sobre la reserva | IA | Con duraciones variables, un índice sobre `(pista, fecha, inicio)` ya no detecta solapes parciales. La clave primaria por media hora sí. | ✔ |
| D15 | 3 | **Migrar** la base de datos existente en vez de borrarla | IA | Para no perder datos. Es lo que se haría en un sistema real. | ✔ |
| D16 | 3 | Datos de demo automáticos solo si la base de datos está vacía, más un comando para regenerarlos | IA | La app «no arranca vacía», pero los datos reales nunca se sobrescriben sin pedirlo. | ✔ |
| D17 | 3 | El buscador busca **en todas las fechas**, no solo en el día seleccionado | IA | Para encontrar a un cliente no hace falta saber qué día reservó. | ✔ |
| D18 | 3 | CSV con `;` y BOM, y neutralizando fórmulas | IA | Excel en español usa `;` como separador y necesita el BOM para mostrar bien las tildes. Además se evita la inyección de fórmulas. | ✔ |
| D19 | 3 | Gráfico en HTML y CSS propios, sin una librería como Chart.js | IA | No hay dependencias ni CDN (requisito no funcional), y el gráfico funciona sin JavaScript. | ✔ |
| D20 | 3 | Dejar sin corregir el problema de las dos pistas a la misma hora para el mismo email | IA | Es una regla de negocio nueva y debe decidirla el alumno. | ✔ (el alumno pidió corregirlo en el prompt 4) |
| D21 | 4 | Prohibir que un mismo email tenga reservas que se solapen en el tiempo (RN8) | A | Una persona no puede jugar en dos pistas a la vez; permitirlo deja pistas reservadas que nadie usa. | ✔ |
| D22 | 4 | Permitir reservas seguidas (p. ej. 18:00–19:30 y 19:30–20:30) | IA | Una persona puede encadenar partidos. Solo se prohíbe estar en dos sitios a la vez. | ✔ |
| D23 | 4 | Comprobar la regla en el código, no con una restricción de la base de datos | IA | Una restricción de solape entre filas no se puede expresar con un índice en SQLite (necesitaría triggers). El riesgo real en un club es mínimo. | ✔ |
| D24 | 4 | `flask demo --reiniciar` borra solo los datos `@example.com` | IA | Se descubrió que el alumno tenía una reserva real en la base de datos; borrarla sin avisar habría sido un error. | ✔ |
| D25 | 5 | Sistema de puntos y niveles, filtro de partidos por nivel y subida de nivel manual desde el panel | A | Equilibrar los partidos según el nivel, como dice el propio prompt: quien juega mucho y bien puede buscar partidos de su nivel, y el admin puede colocar a un jugador nuevo en su nivel real. | ✔ |
| D26 | 5 | Crear los **partidos abiertos** (una reserva busca jugadores y otros se apuntan) | IA | Hasta ahora una reserva era de una sola persona, así que no había «partidos» con otros jugadores que filtrar por nivel. Sin esto, la petición no se podía cumplir. | ✔ |
| D27 | 5 | Puntos **por horas jugadas** (10 por hora), sin registrar resultados | IA | Es lo que pidió el alumno («alguien que juega mucho»). Registrar quién gana requeriría que alguien introdujera los resultados. | ✔ |
| D28 | 5 | 4 niveles con umbrales de 0, 100, 250 y 500 puntos | IA | 100 puntos son unas 10 horas de juego. Los valores están en la constante `NIVELES` para ajustarlos fácilmente. | ✔ |
| D29 | 5 | El nivel del partido es la **media** de los puntos de los apuntados | IA | Así el nivel cambia cuando se apunta alguien, y refleja mejor si el partido está equilibrado que el nivel de quien reservó. | ✔ |
| D30 | 5 | Cualquiera se puede apuntar a cualquier partido, sea del nivel que sea; el nivel solo sirve para filtrar | IA | Es lo más sencillo y no deja a nadie fuera. Exigir un nivel mínimo es una posible mejora (ver sugerencias). | ✔ |
| D31 | 5 | Los puntos **se calculan** en cada consulta (no se guardan); los ajustes del admin se guardan como un **historial** con motivo | IA | Así nunca se desincronizan: si se cancela una reserva, sus puntos desaparecen solos. El historial permite auditar quién subió a quién y por qué. | ✔ |
| D32 | 5 | El admin puede **restar** puntos y dar de alta a un jugador nuevo solo con su email | IA | Para corregir errores y para el caso que planteó el alumno: alguien nuevo que ya juega bien. | ✔ |
| D33 | 5 | Plazas de un partido comprobadas e insertadas en **una sola sentencia SQL** | IA | Evita que dos personas que se apuntan a la vez ocupen una quinta plaza, sin necesidad de bloqueos. | ✔ |
| D34 | 8 | La revisión crítica **solo documenta** los fallos, sin corregir el código; las correcciones quedan para otro prompt | IA | El alumno pidió una revisión, no cambios. Así puede elegir qué arreglar y cada corrección queda como un prompt propio en el registro. | ✔ |
| D35 | 9 | **Clave de jugador** (8 caracteres, una vez al darse de alta) en lugar de cuentas con contraseña o verificación por email | IA | No hay envío de emails (fuera de alcance), así que no se puede verificar el email. Una clave por jugador cierra S1 y S2 sin cambiar el flujo de reserva sin registro. Se guarda solo el hash. | ✔ |
| D36 | 9 | El navegador **recuerda** los emails cuya clave ya se escribió (hasta 5, en la sesión) y se puede «olvidar» | IA | Para no pedir la clave en cada reserva. Contrapartida: en un ordenador compartido hay que pulsar «Olvidar». | ✔ |
| D37 | 9 | Los jugadores anteriores a las claves (y los de demo) se quedan **sin clave** hasta que el admin les genere una; `demo@example.com` recibe la clave fija `DEMO-2026` | IA | Dar una clave automáticamente permitiría que el primero en llegar se quedara con un email ajeno. | ✔ |
| D38 | 9 | Mismo mensaje de error si el email no existe o la clave falla | IA | No revelar qué emails son de jugadores. | ✔ |
| D39 | 9 | Límites por IP en memoria: 5 logins fallidos/15 min, 10 claves fallidas/15 min, 20 altas/hora | IA | Cifras pensadas para un club pequeño. En memoria porque es un único proceso; con varios servidores habría que usar Redis. | ✔ |
| D40 | 9 | Sesión de admin de 60 min sin uso; aviso (no bloqueo) con la contraseña por defecto, salvo en `--produccion`, que no arranca | IA | Bloquear siempre impediría probar la app en local con `admin123`. | ✔ |
| D41 | 9 | CSP sin scripts en línea pero **con estilos en línea** (`'unsafe-inline'` solo en `style-src`) | IA | Las barras del gráfico y del nivel usan `style="width: …%"`. Los estilos en línea tienen mucho menos riesgo que los scripts. | ✔ |
| D42 | 9 | Transacciones explícitas `BEGIN IMMEDIATE` con la conexión en autocommit, y modo WAL | IA | La forma más simple de que comprobación y escritura sean atómicas en SQLite sin cambiar de base de datos. | ✔ |
| D43 | 9 | Configuración del club en **TOML** (`reservas/club.toml`), leído con `tomllib` (biblioteca estándar) | IA | Se edita sin programar y no añade dependencias. Las duraciones se quedan en el código porque están en el esquema. | ✔ |
| D44 | 9 | Migraciones numeradas propias en lugar de Alembic | IA | Alembic exige SQLAlchemy; para 4 versiones basta una función por versión. | ✔ |
| D45 | 9 | Hora del club con `zoneinfo` (`Europe/Madrid`) y el paquete `tzdata` | IA | Windows no trae la base de datos de zonas horarias. | ✔ |
| D46 | 9 | Servidor de producción **waitress** (`python main.py --produccion`) | IA | Funciona en Windows (gunicorn no), y su modelo de un proceso con varios hilos encaja con SQLite y con el límite en memoria. | ✔ |
| D47 | 9 | Logs en `instance/app.log` (rotativo, 1 MB × 5) con los emails pero nunca claves ni contraseñas | IA | El email hace falta para auditar quién hizo qué; es un dato personal, así que el log no debe compartirse. | ✔ |
| D48 | 9 | `ruff` como linter, con reglas de seguridad (`S`, bandit) | IA | Una sola herramienta rápida para estilo, errores probables y seguridad. | ✔ |
| D49 | 9 | Se corrigieron **todos** los hallazgos del prompt 8 en un solo prompt | A | El alumno lo pidió así («corrige todos los puntos»). | ✔ |

## Cambios solicitados

| Prompt | Cambio pedido | Motivo | Resultado |
|---|---|---|---|
| 2 | Crear los documentos del proceso y registrar cada prompt | El enunciado exige documentar las conversaciones y justificar las decisiones | Hecho: estructura de `docs/` y norma en `CLAUDE.md` |
| 3 | Datos de demo, buscador + CSV, 90 minutos y gráfico semanal | Que la app sea más completa y útil para el club, y más fácil de enseñar | Hecho: 40 pruebas superadas y capturas en `docs/capturas/` |
| 4 | Impedir que una persona reserve dos pistas a la misma hora | Fallo de lógica detectado en los datos de demo | Hecho: 48 pruebas superadas y captura del mensaje de error |
| 5 | Puntos por jugador, niveles, filtro de partidos por nivel y subida de nivel desde el panel | Equilibrar los partidos según el nivel de los jugadores *(prompt propio del alumno)* | Hecho: 62 pruebas superadas y 6 capturas nuevas |
| 8 | Revisión crítica de seguridad, mantenibilidad, errores y escalabilidad | Material para el análisis crítico | Hecho: `06_revision_critica.md` con 19 puntos (S1 grave) |
| 9 | Corregir todos los hallazgos de la revisión | Dejar la app sin los fallos encontrados | Hecho: 103 pruebas superadas, linter sin avisos, 3 capturas nuevas; quedan 4 puntos a medias documentados |
| … | | | |
