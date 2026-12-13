# Limitaciones, análisis de resultados y conclusiones

## 1. Limitaciones encontradas al trabajar con la IA

Observaciones reales del proceso, anotadas por el asistente en cada prompt y revisadas por el alumno.

| # | Prompt | Limitación observada | Cómo se gestionó |
|---|---|---|---|
| L1 | 1 | Con un prompt muy abierto («vamos a hacer la actividad»), la IA tomó muchas decisiones de diseño por su cuenta (D3–D10). | La IA preguntó por las dos decisiones principales (tipo de app y tecnología). El resto queda pendiente de validación en `03_decisiones.md`. |
| L2 | 1 | El primer resultado visual no era perfecto: el estilo de la celda «Reservada» de la cuadrícula. | Se detectó revisando capturas de pantalla, no las pruebas. **Lección:** las pruebas automáticas no comprueban el aspecto visual. |
| L3 | 1 | La IA genera mucho código de golpe (unas 900 líneas en la primera iteración), lo que hace más difícil que el alumno lo revise todo. | El alumno revisó el resultado (pruebas, capturas, prueba manual y validación de las decisiones) en lugar del código línea a línea. Pedir cambios más pequeños lo habría hecho más revisable (ver L20). |
| L4 | 3 | La IA cometió errores al generar código: el comando `demo` se escribió sin `@with_appcontext` y, al corregir el buscador, se estropeó el escape de las barras invertidas. | Los detectaron las pruebas automáticas y la IA los corrigió antes de terminar. **Lección:** sin pruebas, esos errores habrían llegado al usuario. |
| L5 | 3 | La IA escribió una prueba incorrecta (la del CSV con comillas). | La IA analizó el fallo y vio que el error estaba en la prueba, no en el código. Hay que revisar también las pruebas que genera la IA, no solo el código. |
| L6 | 3 | Un fallo sutil (`lower()` de SQLite ignora las tildes) no lo detectaron las pruebas iniciales, porque usaban nombres en los que no influía. Apareció al mirar los resultados reales con datos de demo. | Se corrigió y se añadió una prueba con «Álvaro Peña». **Lección:** los datos realistas descubren fallos que los datos de prueba mínimos no ven. |
| L7 | 3 | Un prompt corto («permite reservar 90 minutos») implicaba un cambio grande: modelo de datos, migración, cuadrícula y formulario. La IA tomó sola esas decisiones de diseño (D13–D15). | Las explicó en la respuesta. Quedan pendientes de validar. |
| L8 | 3 | Una regla de negocio no se especificó al principio: un mismo email puede reservar dos pistas a la misma hora. Ni el alumno ni la IA la previeron en la definición inicial. | Se detectó revisando los datos de demo y **se corrigió en el prompt 4** (RN8). **Lección:** la definición inicial que redactó la IA parecía completa, pero le faltaba una regla evidente. Revisarla con criterio propio es imprescindible. |
| L9 | 4 | Un prompt muy corto («corrige lo de las dos pistas») funcionó bien porque el contexto ya estaba en la conversación. Con un asistente sin memoria del hilo habría hecho falta explicar el problema entero. | La IA reconstruyó el problema a partir de su propio registro del prompt 3. |
| L10 | 4 | La regla RN8 se comprueba en el código, no en la base de datos: dos peticiones simultáneas de la misma persona podrían colarse. | Se acepta como riesgo mínimo en un prototipo (D23). En producción se haría con una transacción `BEGIN IMMEDIATE` o con triggers. |
| L11 | 4 | El comando `--reiniciar` que diseñó la IA en el prompt 3 borraba **todas** las reservas. Si se hubiera vuelto a usar tal cual para regenerar la demo, habría borrado la reserva real del alumno. | Revisó la base de datos antes de regenerar, vio la reserva real y cambió el comando. **Lección:** pedir siempre a la IA que compruebe el estado antes de hacer operaciones destructivas. |
| L12 | 5 | El prompt daba por hecho algo que la app no tenía: hablaba de «partidos» con otros jugadores, pero hasta entonces cada reserva era de una sola persona. La IA no preguntó; lo resolvió inventando los «partidos abiertos» y otras ocho decisiones (D26–D33). | Las explicó en la respuesta y quedan pendientes de validar. **Lección:** un prompt de una frase sobre algo nuevo deja mucho diseño en manos de la IA; conviene describir el flujo que se espera o pedir que pregunte antes. |
| L13 | 5 | Las pruebas pasaban, pero las capturas mostraron tres fallos visuales (texto partido en dos líneas y una columna mal nombrada). | Se corrigieron tras revisar las capturas. Confirma la lección de L2: hay que mirar la app, no solo las pruebas. |
| L14 | 5 | La migración dio de alta como jugador el email real del alumno, que habría salido en las capturas del panel de jugadores. | La IA hizo las capturas sobre una copia de la base de datos sin los datos reales. **Lección:** hay que revisar la privacidad de lo que va al informe. |
| L15 | 8 | La propia IA documentó mal un fallo de seguridad: escribió que para cancelar una reserva ajena hacía falta «el email y el código», pero «Mis reservas» muestra el código a quien escriba cualquier email, así que basta el email. Lo diseñó así en el prompt 1 y no lo vio hasta la revisión crítica. | Se verificó con un script en la revisión del prompt 8 (`06_revision_critica.md`, S1). **Lección:** las limitaciones que redacta la IA también hay que comprobarlas; pedir una revisión crítica explícita encontró lo que el desarrollo normal no vio. |
| L16 | 9 | Al corregir los fallos, la IA encontró uno nuevo que no había visto en la revisión del prompt 8: un XSS en los avisos de confirmación del panel (S6). La revisión había dado por buenas las plantillas porque «Jinja escapa el HTML», sin pensar en el HTML que luego se ejecuta como JavaScript. | Se comprobó con el código antiguo y se corrigió. **Lección:** una revisión no garantiza que no haya más fallos; cambiar el código obliga a mirarlo de nuevo. |
| L17 | 9 | La primera vez que se pasaron las pruebas tras el cambio, escribieron un `app.log` con datos de prueba en la carpeta `instance/` real, porque la IA aún no había desactivado el log en la configuración de pruebas. | La IA lo vio al revisar `instance/`, comprobó que solo tenía datos de prueba y lo borró. Las pruebas ya no escriben ahí. |
| L18 | 9 | El arreglo automático de `ruff --fix` dejó una sangría extraña en las listas de imports, y la IA la corrigió con una expresión regular amplia que podía haber movido otras líneas. | Comprobó después que solo había cambiado líneas de imports, y pasó las pruebas y el linter. **Lección:** los cambios masivos automáticos también hay que revisarlos. |
| L19 | 9 | Las 103 pruebas pasaron a la primera, pero eso no prueba que detecten los fallos. | Para la prueba de concurrencia, la IA quitó a propósito `IMMEDIATE` y comprobó que la prueba fallaba. Las capturas detectaron dos fallos visuales que las pruebas no ven (un botón fuera de la tarjeta y un texto cortado). |
| L20 | 9 | Un prompt muy corto («corrige todos los puntos») desencadenó el cambio más grande del proyecto: unos 20 archivos, una migración de la base de datos y 15 decisiones de diseño tomadas por la IA (D35–D48), entre ellas cambiar cómo se identifican los usuarios. | Quedan documentadas para validar. **Lección:** pedir «todo» de golpe deja mucho diseño en manos de la IA; se podría haber ido hallazgo por hallazgo. |
| L21 | 11 | El alumno delegó en la IA su parte escrita (valoraciones, análisis y conclusiones). Así, la IA evalúa su propio trabajo, con el riesgo de ser poco crítica consigo misma. | Todo ese texto está marcado como redactado por la IA, se basa solo en hechos del registro y señala también los fallos de la IA (L15, L16, L20). El alumno lo ha dado por bueno. |

## 2. Limitaciones de la aplicación (prototipo)

- No envía emails reales: el código de reserva solo se muestra en pantalla.
- ~~No hay cuentas de usuario: cualquiera que conozca el email de otra persona puede cancelarle las reservas~~ (detectado en el prompt 8, S1). **Corregido en el prompt 9** con la clave de jugador.
- *(Prompt 9)* No se verifica que un email sea de quien lo escribe (no se envían emails): alguien puede registrar primero el email de otra persona y quedarse con su clave. Esa persona tendría que pedir una clave nueva en el club.
- *(Prompt 9)* La clave de jugador solo se ve una vez; si se pierde, hace falta el admin. Viaja en la cookie de sesión firmada (no cifrada) solo hasta que se muestra.
- *(Prompt 9)* Los límites de intentos están en memoria: se reinician al reiniciar la app y no se comparten entre varios servidores.
- *(Prompt 9)* Sigue habiendo una única contraseña de administración: el log guarda la IP, pero no qué persona hizo cada acción. Por el mismo motivo, alguien podría saltarse RN4 y RN8 usando otro email.
- Usa la hora local del servidor, sin gestión de zonas horarias.
- *(Prompt 5)* Los puntos dependen del email: alguien podría apuntarse con el email de otra persona y darle puntos,
  o usar otro email para empezar de cero. Tampoco se comprueba que los apuntados jueguen de verdad.
- *(Prompt 5)* Los puntos miden cuánto juega alguien, no lo bien que juega: no se registran resultados. El nivel
  «real» depende de los ajustes manuales del admin.
- *(Prompt 5)* Si quien reservó cancela un partido abierto, los apuntados no reciben ningún aviso: solo lo ven en
  «Mis reservas», donde desaparece.
- SQLite es suficiente para un club pequeño, pero no para mucha concurrencia.
- La contraseña de administración por defecto (`admin123`) debe cambiarse si se despliega (desde el prompt 9 la app avisa y el modo `--produccion` no arranca con ella).
- ~~Si no se define `SECRET_KEY`, la clave cambia en cada arranque~~ (corregido en el prompt 9: se guarda en `instance/secret_key`).
- *(Prompt 9)* Los emails de los jugadores quedan en `instance/app.log`: es un dato personal y el log no debe compartirse.
- *(Revisión del prompt 8)* Otros riesgos de seguridad, errores, mantenibilidad y escalabilidad, con su gravedad, en `06_revision_critica.md`.

## 3. Análisis de resultados

*Redactado por la IA a petición del alumno (prompt 11), a partir del registro de prompts, las pruebas y las
capturas. Los datos son reales; las valoraciones son una propuesta que el alumno ha dado por buena.*

### 3.1. Cumplimiento de requisitos

Se cumplen los **18 requisitos funcionales y las 13 reglas de negocio** de `01_definicion_proyecto.md`. Se
comprobaron de tres formas: pruebas automáticas, capturas de pantalla y la prueba manual que hizo el alumno el
13/12/2026, sin encontrar fallos.

| Bloque | Requisitos | Cómo se comprobó |
|---|---|---|
| Reservas y disponibilidad | RF1–RF4, RF8, RN1–RN4, RN6, RN7 | `tests/test_reservas.py`; capturas 01, 02 y 14 |
| Consulta y cancelación | RF5, RF6, RN5 | `tests/test_cancelacion.py`; captura 15 |
| Panel de administración | RF7, RF9–RF11 | `tests/test_admin.py`; capturas 07 y 07b |
| Datos de demostración | RF12 | `tests/test_demo_y_migraciones.py` |
| Una pista a la vez | RN8 | `tests/test_reservas.py`, prueba de concurrencia en `tests/test_robustez.py`; captura 04 |
| Partidos, puntos y niveles | RF13–RF16, RN9–RN11 | `tests/test_partidos.py`; capturas 08b–12 |
| Clave de jugador y límites | RF17, RN12, RN13 | `tests/test_seguridad.py`; capturas 13–15 |
| Registro de actividad | RF18 | `tests/test_robustez.py` (E4) |

### 3.2. Calidad

| Indicador | Valor |
|---|---|
| Pruebas automáticas | **103 superadas**: 21 (prompt 1) → 40 (3) → 48 (4) → 62 (5) → 103 (9) |
| Linter | `ruff` con reglas de estilo, errores probables y seguridad: sin avisos |
| Tamaño | Unas 2 300 líneas de Python en `reservas/`, 1 000 de plantillas, CSS y JS, y 1 100 de pruebas |
| Estructura | Lógica de negocio separada de Flask (`reservas/servicios/`, 5 módulos), configuración en `club.toml`, migraciones numeradas |
| Seguridad | Revisión crítica con 19 puntos más uno encontrado al corregir: 16 corregidos y 4 a medias, todos documentados (`06_revision_critica.md`) |

El dato más importante es que **las pruebas no bastaban para saber si la app era segura**. Con 62 pruebas
superadas, cualquiera que conociera el email de otra persona podía cancelarle las reservas (S1). Lo descubrió una
revisión pedida expresamente, no el desarrollo normal. Tampoco detectan las pruebas los fallos visuales: las capturas
encontraron siete (L2, uno en el prompt 3, L13 y dos en el prompt 9).

### 3.3. Eficacia de los prompts

| Prompt | Tipo | ¿A la primera? | Por qué |
|---|---|---|---|
| 1 | Inicial, muy abierto | Sí, con muchas decisiones de la IA | La IA preguntó lo esencial y decidió el resto (L1) |
| 3 | Cuatro mejoras concretas | Sí, tras 7 correcciones que hizo la propia IA | Cada mejora estaba bien delimitada; la IA verificó su trabajo |
| 4 | Corrección de 9 palabras | Sí | El contexto ya estaba en la conversación (L9) |
| 5 | Propio, una frase larga | Sí, pero con 9 decisiones inventadas | Daba por hecho algo que la app no tenía (L12) |
| 8 | Revisión crítica | Sí | Pedir cuatro aspectos concretos dio una revisión ordenada |
| 9 | «Corrige todos» | Sí, pero con 15 decisiones de diseño | Pedir todo de golpe dejó mucho diseño en manos de la IA (L20) |

**Patrón:** los prompts **concretos** (3, 4, 8) dieron el resultado esperado; los **abiertos o ambiguos** (1, 5, 9)
también funcionaron, pero a costa de que la IA decidiera por su cuenta cosas importantes, que luego hubo que validar.

### 3.4. Tiempo y esfuerzo

El proyecto se hizo en **11 prompts y 4 días de trabajo** (8, 9, 10 y 13 de diciembre de 2026) sin escribir código a
mano. No se midieron las horas. El esfuerzo del alumno se fue en decidir qué pedir, probar la app, revisar las
capturas y validar las decisiones, no en programar. Hacer a mano lo mismo (app, 103 pruebas, migraciones y una
revisión de seguridad) habría exigido saber Flask, SQLite y seguridad web; con la IA hizo falta, sobre todo, criterio
para revisar lo que hacía.

## 4. Conclusiones

*Redactadas por la IA a petición del alumno (prompt 11), como propuesta basada en lo ocurrido en el proyecto.*

1. **La IA es muy eficaz generando código que funciona**, y aún más cuando comprueba su propio trabajo: casi todos
   los errores los detectaron sus propias pruebas y capturas antes de llegar al alumno (L4, L6, L13).
2. **Que funcione no significa que esté bien.** El fallo más grave (S1) estuvo en la app desde el prompt 1 hasta el 8, con 62 pruebas
   superadas, sin que nadie lo viera, y la propia IA lo había documentado mal (L15). Solo apareció al pedir una revisión crítica, y al
   corregirlo apareció otro (S6, L16). Una revisión de seguridad hay que pedirla expresamente, y pronto.
3. **La IA toma decisiones cuando el prompt no las toma.** En este proyecto tomó sola 42 de las 49 decisiones registradas (el alumno, 6, y una fue conjunta). Casi todas
   eran razonables y se validaron, pero algunas cambiaban el producto (los partidos abiertos, la clave de jugador).
   Un prompt más detallado, o pedirle que pregunte antes, reparte mejor ese poder.
4. **Documentar sobre la marcha fue clave.** La norma de `CLAUDE.md` y `ESTADO.md` permitieron retomar el trabajo
   días después con prompts muy cortos y dejaron trazado el proceso para este informe.
5. **El papel del alumno cambia de programar a supervisar:** decidir, probar, revisar capturas y validar. Ese trabajo
   no se puede delegar del todo: cuando también se delega la parte escrita, la IA acaba evaluando su propio
   trabajo (L21).

**Qué se haría distinto:** pedir la revisión de seguridad justo después del prompt 1; describir el flujo esperado en
los prompts de funcionalidades nuevas (prompt 5); y corregir los hallazgos de uno en uno, validando cada decisión
antes de seguir.
