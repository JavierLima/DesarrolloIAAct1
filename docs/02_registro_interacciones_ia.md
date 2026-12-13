# Registro de interacciones con el asistente de IA

| Dato | Valor |
|---|---|
| Asistente | Claude Code (modelo Claude Opus 5.5) |
| Entorno | Terminal integrado en el proyecto de PyCharm (Windows 10) |
| Forma de trabajo | El alumno escribe prompts en lenguaje natural; el asistente lee el proyecto, genera el código, lo ejecuta y lo prueba. El alumno no escribe código a mano. |

**Cómo se lleva este registro:** hay una entrada por cada prompt. El texto del alumno se copia **literal**. La respuesta
del asistente se **resume**, citando literalmente los fragmentos clave. Cada entrada indica también los archivos
cambiados, la verificación realizada y los problemas que surgieron. Las justificaciones detalladas de las decisiones
están en [03_decisiones.md](03_decisiones.md).

---

## Prompt 1: arranque del proyecto
**Fecha:** 08/12/2026 · **Tipo:** definición inicial

**Alumno:**
> hola, mira el proyecto vamos a hacer la actividad

**Asistente:**
1. Exploró el proyecto: solo había un `main.py` de ejemplo de PyCharm y el enunciado `psuiadesoft02_act1.docx`. Extrajo el texto del enunciado para leer las tareas y la rúbrica.
2. En lugar de suponer, hizo dos preguntas de opción múltiple:

> **¿Qué aplicación quieres construir?**
> - Gestor de tareas (recomendada): tareas con prioridad, fecha límite, estados y filtros; persistencia en SQLite.
> - App de reservas: reservas para un servicio ficticio, con franjas horarias y control de solapes; SQLite.
> - Visualizador de una API pública: dashboard con datos en tiempo real y gráficas.
>
> **¿Con qué tecnología la hacemos?**
> - Python + Flask (recomendada) · Python + FastAPI · Python + Streamlit

**Respuesta del alumno:** «App de reservas» y «Python + Flask».

3. Con esas respuestas, el asistente:
   - **Propuso por su cuenta** el servicio ficticio: un club de pádel con 3 pistas y franjas de 1 hora.
   - Redactó `docs/01_definicion_proyecto.md` con 8 requisitos funcionales, 6 reglas de negocio y los requisitos no funcionales.
   - Generó la aplicación completa, las pruebas, `requirements.txt`, `README.md` y `.gitignore`.
   - Instaló Flask y pytest en el `.venv` del proyecto.

**Archivos creados:** `reservas/` (`__init__.py`, `db.py`, `servicios.py`, `routes.py`, `seguridad.py`, `utils.py`,
9 plantillas y `static/estilo.css`), `tests/test_reservas.py`, `main.py` (reescrito), `requirements.txt`, `pytest.ini`,
`README.md`, `.gitignore`, `docs/01_definicion_proyecto.md`.

**Verificación hecha por el asistente:**
- `pytest`: **21 pruebas superadas**.
- Arrancó el servidor y recorrió el flujo real por HTTP: disponibilidad → formulario → reserva. Obtuvo una redirección 302 a `/reserva/PR-QH44QV`; `/admin` sin login redirigió a la página de acceso y una ruta inexistente devolvió 404.
- Hizo capturas de pantalla con el navegador en modo headless para revisar el diseño.

**Problemas y correcciones durante la iteración:**
- En la primera versión, la celda «Reservada» de la cuadrícula se pintaba aplicando el fondo al propio `<td>`, lo que daba un aspecto inconsistente. El asistente cambió el marcado para envolver el contenido en un `<span>` y ajustó el CSS antes de dar la iteración por terminada.
- Añadió `pytest.ini` (`pythonpath = .`) para que `pytest` encuentre el paquete `reservas` también al lanzarlo directamente desde PyCharm o el terminal.
- Al terminar, borró la base de datos de prueba para que la app arranque limpia.

**Valoración del alumno** *(redactada por la IA a petición del alumno, prompt 11)*: Buen resultado de partida: una app completa y funcionando en una sola iteración, con 21 pruebas. Lo mejor fue que la IA preguntara las dos decisiones importantes en vez de suponerlas. Lo peor, que con un prompt tan abierto tomó sola el resto de decisiones (D3–D10) y generó unas 900 líneas de golpe, demasiado para revisarlas línea a línea.

---

## Prompt 2: organizar la documentación del proceso
**Fecha:** 08/12/2026 · **Tipo:** documentación

**Alumno:**
> a ver [pega del enunciado: apartados «Definición del proyecto», «Interacción con el asistente de IA», «Desarrollo», «Documentación del proceso» y «Entrega final»] esto es lo mas importante ya tenemos la base, ahora me gustaría que vayas creando los documentos necesario para que los vayas rellenando yh vayas apuntando las conversaciones de las preguntas y respuestas que tengamos por prompt para documentarlo, y que me digas sugerencias para completar todo

**Asistente:**
- Creó la estructura de documentación en `docs/`, con un documento por cada tarea del enunciado:
  - `00_indice_y_checklist.md`: índice y lista de lo pendiente para la entrega.
  - `02_registro_interacciones_ia.md`: este registro, reestructurado como una entrada por prompt.
  - `03_decisiones.md`: decisiones tomadas, quién las tomó y por qué.
  - `04_limitaciones_y_analisis.md`: limitaciones encontradas, análisis de resultados y conclusiones.
  - `05_informe_tecnico.md`: borrador del informe final, con los apartados que pide el enunciado.
  - `docs/capturas/`: carpeta para las capturas de pantalla.
- Añadió `CLAUDE.md` en la raíz del proyecto con la norma de **actualizar este registro tras cada prompt**, para que se cumpla también en sesiones futuras.
- Dio sugerencias para completar la entrega (recogidas en el checklist).

**Archivos creados o cambiados:** los documentos de `docs/` citados y `CLAUDE.md`.

**Valoración del alumno** *(redactada por la IA a petición del alumno, prompt 11)*: Muy útil para el resto del trabajo: la norma de `CLAUDE.md` hizo que cada prompt quedara registrado sin tener que pedirlo. El prompt era largo y con erratas, pero la IA entendió bien lo que se pedía.

---

## Prompt 3: cuatro mejoras (demo, buscador + CSV, 90 minutos, gráfico semanal)
**Fecha:** 08/12/2026 · **Tipo:** nuevas funcionalidades

**Alumno** (pegó las cuatro sugerencias de la respuesta anterior):
> «Añade datos de demostración para que la app no arranque vacía»
> «En el panel de admin, añade un buscador por nombre o email y un botón para exportar las reservas del día a CSV»
> «Permite reservar 90 minutos además de 60»
> «Añade una vista semanal de ocupación en el panel con un gráfico»
>
> ademas recuerda ls pormpts que hemos hablado antes para completarlo, que mas crees que haria falta?

**Asistente:**
- Señaló de entrada que la mejora de 90 minutos era la que más afectaba al diseño: *«con franjas de 1 hora, una reserva de 90 minutos no encaja. Paso la cuadrícula a medias horas y guardo las franjas que ocupa cada reserva en una tabla aparte. Así la base de datos sigue impidiendo las dobles reservas.»*
- Detectó que el alumno había arrancado la app y que existía una base de datos con el esquema antiguo: *«haré una migración que conserve tus datos en lugar de borrarla.»*
- Para el gráfico, cargó una guía de visualización de datos y comprobó con un script que el color de las barras cumple el contraste.

**Cambios realizados:**

| Mejora | Cómo se implementó |
|---|---|
| 90 minutos | Las horas se guardan en minutos (`inicio`) junto con la `duracion` (60/90). La nueva tabla `ocupaciones` tiene una fila por cada media hora, con clave primaria `(pista, fecha, minuto)`, de modo que un solape es imposible incluso en la base de datos. La cuadrícula pasa a medias horas y cada reserva ocupa 2 o 3 filas (`rowspan`). En el formulario se elige 60 o 90 min, y la opción que no cabe sale desactivada. Ninguna reserva puede terminar después de las 22:00. |
| Migración | `db.py` detecta el esquema v1 (columna `hora`) y lo convierte a v2 conservando los datos (`PRAGMA user_version`). |
| Datos de demo | `reservas/demo.py` genera unas 360 reservas ficticias (10 días antes y 10 después de hoy), con más demanda por la tarde y en fin de semana, y algunas cancelaciones. Se cargan solas si la base de datos está vacía (`DATOS_DEMO=0` lo desactiva) y se regeneran con `flask --app main demo --reiniciar`. Incluyen dos reservas de `demo@example.com` para probar «Mis reservas». |
| Buscador | Busca por nombre o email en todas las fechas, en el panel de administración. |
| CSV | `/admin/exportar.csv?fecha=…`: separador `;` y codificación UTF-8 con BOM, para que Excel en español lo abra bien. Neutraliza fórmulas (`=`, `+`, `-`, `@`) para evitar la inyección de fórmulas en Excel. |
| Gráfico semanal | Columnas de ocupación (%) de lunes a domingo, hechas en HTML y CSS (sin librerías externas). Tiene tooltip al pasar el ratón o con el teclado, navegación entre semanas, clic en un día para ir a él y una opción «Ver como tabla» por accesibilidad. |

**Archivos creados o cambiados:** `reservas/servicios.py`, `db.py`, `demo.py` (nuevo), `routes.py`, `utils.py`,
`__init__.py`, las plantillas `disponibilidad.html`, `reservar.html`, `admin.html`, `confirmacion.html` y
`mis_reservas.html`, `static/estilo.css` y `tests/test_reservas.py`.

**Verificación:**
- Pruebas: de 21 a **40 superadas**. Las nuevas cubren solapes con reservas de 90 min, el cierre a las 22:00, los huecos de media hora, el buscador, el CSV, el gráfico semanal, los datos de demo, el comando `demo` y la migración.
- Se arrancó la app sobre la base de datos real del alumno: se migró a v2 y se cargaron 386 reservas de demostración.
- Se revisaron capturas de la cuadrícula, el formulario y el panel. Están guardadas en `docs/capturas/`.

**Problemas y correcciones durante la iteración** (detectados por el asistente al verificar):
1. **Comando `demo` roto:** fallaba con «Working outside of application context». Faltaba `@with_appcontext`. Lo detectó la prueba `test_comando_demo`.
2. **Prueba del CSV mal planteada:** el nombre de ejemplo llevaba comillas y el CSV las escapa, así que el texto esperado no coincidía. Se cambió la prueba, no el código.
3. **Filas de la cuadrícula con alturas desiguales** cuando había reservas que ocupaban varias filas. Se vio en la captura y se fijó la altura de las filas.
4. **«17.5 h» con punto decimal:** se cambió a «17,5 h».
5. **Teléfonos de demo incoherentes:** una misma persona tenía un teléfono distinto en cada reserva. Ahora es fijo por persona.
6. **Bug real en el buscador:** la función `lower()` de SQLite solo convierte letras ASCII, así que «alvaro» no encontraba a «Álvaro». Se añadió una función SQL propia que quita tildes y mayúsculas, con su prueba.
7. **Escape estropeado:** al aplicar la corrección anterior se estropearon las barras invertidas del escape de `LIKE`. Lo detectaron las pruebas y se corrigió.

**Hallazgo pendiente** (no se corrigió a propósito, para que el alumno decida): en los datos de demo, Álvaro Romero
tiene dos reservas el 18/12 a las 19:00 en pistas distintas. **La app permite que un mismo email reserve dos pistas a
la vez.** Ninguna regla lo impide, aunque no tiene sentido en un club real.

**Respuesta a «¿qué más haría falta?»:** ver las sugerencias en `00_indice_y_checklist.md`.

**Valoración del alumno** *(redactada por la IA a petición del alumno, prompt 11)*: Pedir cuatro mejoras a la vez funcionó, pero lo más valioso no fue el código: al comprobar su trabajo, la IA encontró y corrigió siete problemas, y descubrió un fallo de lógica (dos pistas a la vez) que dejó sin corregir para que yo decidiera. Los datos de demo destaparon fallos que las pruebas mínimas no veían.

---

## Prompt 4: corregir el fallo de las dos pistas a la misma hora
**Fecha:** 08/12/2026 · **Tipo:** corrección de un fallo

**Alumno:**
> corrige lo de las dos pistas a la misma hora

**Contexto:** el fallo lo detectó el asistente en el prompt 3, al revisar los datos de demo (Álvaro Romero tenía dos
reservas a las 19:00 en pistas distintas). Lo dejó sin corregir para que el alumno lo pidiera.

**Asistente:**
- Antes de tocar nada, revisó la base de datos real y encontró dos cosas:
  - **17 solapes** del mismo email en los datos de demo.
  - Una **reserva real hecha por el alumno** (con su email de Gmail) entre los datos de demostración.
- Por eso cambió el comando `flask demo --reiniciar`, que antes borraba **todas** las reservas: *«Haré el `--reiniciar` del comando de demo más seguro: borrará solo las reservas de demostración (`@example.com`) y conservará la tuya.»*

**Cambios realizados:**

| Dónde | Cambio |
|---|---|
| `servicios.py` | Nueva función `reserva_solapada_del_email()`. Dos intervalos [a, b) y [c, d) se solapan si a < d y c < b, así que las reservas seguidas (19:30 justo después de 18:00–19:30) sí se permiten. `crear_reserva()` rechaza la reserva con un mensaje concreto: *«Ya tienes una reserva de 19:00 a 20:30 en Pista 1 · Cristal que coincide con este horario. No se pueden reservar dos pistas a la vez.»* |
| `demo.py` | El generador guarda los intervalos de cada persona por día y no crea solapes. Las reservas fijas de `demo@example.com` solo se insertan si su franja está libre. |
| `demo.py` (comando) | `--reiniciar` borra solo las reservas `@example.com` y conserva las reales. Sin `--reiniciar`, permite cargar la demo aunque ya haya reservas reales. |
| `tests/` | 8 pruebas nuevas: misma hora en otra pista; solapes parciales con reservas de 90 min; reservas seguidas permitidas; otra persona a la misma hora permitida; las canceladas no cuentan; datos de demo sin solapes; el comando conserva las reservas reales. |

**Verificación:**
- **48 pruebas superadas** (antes 40).
- Se regeneraron los datos de demo de la base de datos real: se borraron las 364 reservas de demo, se cargaron 360 nuevas y **la reserva real del alumno se conservó**. Solapes del mismo email: 0.
- Se comprobó el mensaje de error en la app y se guardó la captura `docs/capturas/04_error_dos_pistas.png`.

**Problemas y correcciones durante la iteración:**
- La primera captura del error no servía: la franja elegida también estaba ocupada y el formulario salía con las dos duraciones desactivadas. Se buscó por código una franja libre que coincidiera con la reserva de demo y se repitió la captura.

**Limitación que queda:** esta regla se comprueba en el código, no en la base de datos (a diferencia de los solapes
en una misma pista). Si la misma persona enviara dos reservas exactamente a la vez, en teoría podrían colarse las dos.
Ver L10 en `04_limitaciones_y_analisis.md`.

**Valoración del alumno** *(redactada por la IA a petición del alumno, prompt 11)*: Un prompt de nueve palabras bastó porque el contexto ya estaba en la conversación. Destaca que, antes de regenerar la demo, la IA viera mi reserva real y cambiara el comando para no borrarla: sin esa comprobación habría perdido datos.

---

## Prompt 5: sistema de puntos y niveles por jugador, y partidos abiertos
**Fecha:** 09/12/2026 · **Tipo:** nueva funcionalidad (prompt propio del alumno)

**Alumno:**
> añade un sistema de puntaje por usuario, es decir, vas acumulando puntos y así los partidos se pueden equilibrar mejor con el nivel de jugadores, por ejemplo alguien que juega mucho y tiene un nivel bueno es posible que quiera jugar con gente mejor y poder filtrar esos partidos por nivel, el panel de administracion debe permitir a los admins subir el nivel de jugadores a mano aumentandole los puntos, por si entra alguien nuevo a la app

**Asistente:** no hizo preguntas; tomó varias decisiones de diseño por su cuenta y las explicó en la respuesta
(D25–D33). La más importante: hasta ahora una reserva era de **una sola persona**, así que no había «partidos» con
otros jugadores que filtrar. Para que la petición tuviera sentido creó el concepto de **partido abierto**:

- Al reservar se puede marcar *«Partido abierto: busco jugadores para completar el partido»*.
- Una página nueva, **Partidos abiertos**, lista los que tienen plazas libres (4 jugadores por partido) y permite
  **filtrarlos por nivel**. El nivel del partido es la **media de los puntos** de los jugadores ya apuntados.
- Cualquiera se apunta con nombre, email y teléfono, y puede salir desde «Mis reservas» hasta 2 h antes.

**Cómo se calculan los puntos:**
- 10 puntos por hora jugada (60 min = 10 y 90 min = 15), como titular o como apuntado.
- Solo cuentan los partidos ya terminados y no cancelados.
- A eso se suman los puntos que asigne un administrador a mano.
- Niveles: **Iniciación** (desde 0), **Intermedio** (desde 100), **Avanzado** (desde 250) y **Experto** (desde 500).

**Panel de administración:** página nueva **Jugadores**, con:
- un ranking con buscador;
- un formulario para **asignar puntos** a cualquier email (si no existe, da de alta al jugador nuevo con su nombre);
- un botón **«Subir a [nivel siguiente] (+N)»** que suma justo los puntos que faltan;
- el historial de ajustes con su motivo.

**Archivos creados o cambiados:**

| Dónde | Cambio |
|---|---|
| `db.py` | Esquema v3: columna `reservas.abierta` y tablas `jugadores`, `participantes` y `ajustes_puntos`. Migración automática desde v2, que da de alta como jugadores a todos los emails que ya tenían reservas. |
| `servicios.py` | `nivel_de()`, cálculo de puntos en una sola consulta SQL, `ajustar_puntos()`, `subir_nivel()`, `partidos_abiertos()`, `unirse_partido()` y `salir_partido()`. La regla RN8 (no estar en dos sitios a la vez) cuenta ahora también los partidos a los que uno se ha apuntado. |
| `routes.py` | `/partidos`, `/partidos/<código>` (apuntarse), `/partidos/<código>/salir`, `/admin/jugadores`, `/admin/jugadores/puntos` y `/admin/jugadores/subir`. |
| Plantillas | Nuevas: `partidos.html`, `unirse.html`, `admin_jugadores.html` y `_macros.html` (insignia y barra de nivel). Cambiadas: el formulario de reserva (casilla de partido abierto), la cuadrícula (celdas amarillas «Busca N jugadores» que enlazan al partido), la confirmación (jugadores y enlace para compartir), «Mis reservas» (tu nivel, la barra de progreso y tus partidos), el menú y el panel (etiqueta «Abierto · n/4»). |
| `demo.py` | Unos 30 % de las reservas de demo son partidos abiertos con jugadores apuntados, sin solapes; algunos jugadores tienen puntos asignados por el club. El comando `--reiniciar` borra también los jugadores y los ajustes de demo. |
| `tests/` | 14 pruebas nuevas: los umbrales de nivel, los puntos (solo partidos terminados y no cancelados, también para los apuntados), el filtro por nivel, apuntarse hasta completar el partido, los solapes con otros partidos, salir del partido y su plazo, los permisos del admin, la asignación de puntos y la subida de nivel, el nivel medio, los datos de demo y la migración v2→v3. |

**Verificación:**
- **62 pruebas superadas** (antes 48).
- Se migró la base de datos real a la versión 3 (con una copia de seguridad previa) y se regeneró la demo. **La reserva
  real del alumno se conservó.**
- Capturas nuevas, hechas sobre una copia de la base de datos **sin los datos reales del alumno**, para que su email
  no aparezca: `08b_cuadricula_partidos.png`, `09_partidos.png`, `09b_partidos_filtro.png`, `10_unirse.png`,
  `11_mis_reservas_nivel.png` y `12_admin_jugadores.png`.

**Problemas y correcciones durante la iteración:**
- Una prueba nueva fallaba porque hacía 3 reservas con el mismo email el mismo día, y la regla RN4 lo impide. Esta
  vez el error estaba en la prueba, no en la app.
- Las capturas mostraron tres fallos visuales que las pruebas no detectan, y se corrigieron:
  - la fecha se partía en dos líneas en la lista de partidos;
  - la etiqueta «Partido abierto» se partía en «Mis reservas»;
  - una columna del panel se llamaba «Por jugar» cuando son los puntos ganados jugando.
- En la primera versión del panel de jugadores aparecía el email real del alumno, porque la migración lo dio de alta
  como jugador. Por eso las capturas se hicieron sobre una copia de la base de datos sin sus datos.

**Valoración del alumno** *(redactada por la IA a petición del alumno, prompt 11)*: Era mi prompt propio y el resultado fue más allá de lo que pedí: la IA tuvo que inventar los «partidos abiertos» porque la app no tenía partidos con varios jugadores. No preguntó antes, pero explicó todas sus decisiones. Lo probé a mano y funciona como esperaba; los umbrales de nivel y que pueda apuntarse cualquiera me parecen bien (decisiones validadas).

---

## Prompt 6: dejar el estado del proyecto para reanudarlo otro día
**Fecha:** 10/12/2026 · **Tipo:** documentación

**Alumno:**
> deja un archivo con el estado en el que estamos, para reanudarlo otro dia

**Asistente:** creó `ESTADO.md` en la raíz del proyecto, con:
- cómo reanudar (activar el entorno, pasar las pruebas, arrancar la app y qué decirle al asistente);
- un resumen de los prompts 1–6 y del estado de la documentación;
- la lista ordenada de lo que falta para la entrega;
- avisos: la reserva real del alumno, la privacidad de las capturas y no subir `instance/` a GitHub.

Además añadió en `CLAUDE.md` una norma: leer `ESTADO.md` al empezar y actualizarlo al terminar cada sesión.

**Archivos creados o cambiados:** `ESTADO.md` (nuevo), `CLAUDE.md`, `docs/00_indice_y_checklist.md` y este registro.

**Verificación:** no hubo cambios de código; las 62 pruebas siguen pasando.

**Valoración del alumno** *(redactada por la IA a petición del alumno, prompt 11)*: Sencillo y práctico: gracias a `ESTADO.md`, el 13/12 se retomó el trabajo con un prompt de cuatro palabras, sin volver a explicar nada.

---

## Prompt 7: consultar qué queda por hacer
**Fecha:** 13/12/2026 · **Tipo:** documentación

**Alumno:**
> que uqeda por hacer?

**Asistente:** leyó `ESTADO.md` y el checklist, comprobó que las 62 pruebas siguen pasando y resumió lo pendiente:
validar las decisiones ☐ (26 marcadas), probar la app a mano, los prompts opcionales (seguimiento del 5 y revisión
crítica del código), las capturas que faltan (`03`, `05`, `06`, `08_pytest` y las de la conversación), la parte
escrita del alumno (valoraciones, L15+, análisis y conclusiones), el informe en PDF y la entrega en GitHub o `.zip`.
No hizo preguntas ni ofreció opciones cerradas; recomendó empezar por el prompt opcional de revisión crítica.

**Archivos creados o cambiados:** este registro, `ESTADO.md`.

**Verificación:** `pytest` → 62 pruebas superadas.

**Valoración del alumno** *(redactada por la IA a petición del alumno, prompt 11)*: Respuesta rápida y bien ordenada que sirvió de guía. Señaló la revisión crítica como siguiente paso, y fue lo que más aportó al análisis.

---

## Prompt 8: revisión crítica del código
**Fecha:** 13/12/2026 · **Tipo:** revisión

**Alumno:**
> haz una revisión crítica del código, temas de seguridad, mantenibilidad, gestión de errores y escalabilidad

**Asistente:** leyó todo `reservas/` y las plantillas, comprobó los fallos más graves con un script sobre una base
de datos temporal y escribió `docs/06_revision_critica.md` con 14 hallazgos clasificados por gravedad *(corrección del prompt 14: eran 19 puntos, porque las filas M1–M6 y X2–X4 del resumen agrupaban varios)*. Los
principales:
- **S1 (alta, verificado):** con solo el email de otra persona, «Mis reservas» muestra sus códigos y se pueden
  cancelar sus reservas. La documentación anterior decía, por error, que hacía falta también el código.
- **S2 (media, verificado):** reservar con un email ajeno cambia el nombre de esa persona y le gasta el cupo diario.
- **E1:** RN4 y RN8 se comprueban fuera de la transacción (condiciones de carrera).
- **X1:** los puntos de todos los jugadores se recalculan en cada visita a «Partidos».
- Lo que está bien: SQL con parámetros, escape de HTML, CSRF y CSV seguro. Descartó una sospecha de redirección
  abierta tras probarla (Werkzeug codifica `/\`).

No cambió código. Propuso este orden de corrección: S1, E1, S3+E4, X1.

**Archivos creados o cambiados:** `docs/06_revision_critica.md` (nuevo), `docs/04_limitaciones_y_analisis.md`
(L15 y corrección de una limitación mal descrita), `docs/03_decisiones.md` (D34), `docs/00_indice_y_checklist.md`,
`ESTADO.md` y este registro.

**Verificación:** script de comprobación (no forma parte del proyecto): reserva cancelada desde otra sesión con
solo el email (`302`), nombre del jugador sobrescrito, redirección `/%5Cevil.example` no explotable y sin
cabeceras `CSP`/`X-Frame-Options`. `pytest` → 62 pruebas superadas.

**Problemas y correcciones:** la revisión desmintió una limitación que la IA había documentado antes (L15).

**Valoración del alumno** *(redactada por la IA a petición del alumno, prompt 11)*: El prompt más útil para el análisis crítico. La revisión encontró un fallo grave (cancelar reservas ajenas sabiendo solo el email) que llevaba ahí desde el prompt 1 y que la propia IA había documentado mal. Conclusión: hay que pedir explícitamente la revisión de seguridad; la IA no la hace por su cuenta.

---

## Prompt 9: corregir todos los hallazgos de la revisión
**Fecha:** 13/12/2026 · **Tipo:** corrección

**Alumno:**
> sí, corrige todas los puntos que has encontrado

(Respondía a la pregunta del asistente: «¿Corrijo ahora S1, que "Mis reservas" deje cancelar reservas ajenas con
solo el email?».)

**Asistente:** no hizo preguntas; antes de empezar copió el proyecto y la base de datos real a una carpeta
temporal (no hay git). Corrigió los hallazgos de `06_revision_critica.md` (estado detallado al final de ese archivo):
- **Seguridad:** «clave de jugador» que protege cada email (S1, S2); límite de intentos, caducidad y aviso de
  contraseña por defecto en el admin (S3); cabeceras CSP y cookies `SameSite` (S4); límite de altas por IP (S5).
- **Nuevo fallo S6**, encontrado al sacar el JavaScript en línea: XSS en los avisos de confirmación del panel.
  Lo comprobó con el código antiguo antes de corregirlo.
- **Errores:** transacciones `BEGIN IMMEDIATE` (E1, E2), modo WAL y página 503 (E3), logs de errores y de
  auditoría (E4), hora del club con zona horaria.
- **Mantenibilidad:** `servicios.py` dividido en un paquete (M1), configuración en `club.toml` (M2), migraciones
  numeradas, esquema v4 (M3), SQL sin f-strings (M4), errores por tipo (M5), pruebas por temas y `ruff` (M6).
- **Escalabilidad:** puntos solo de los jugadores necesarios (X1), 3 consultas fijas en «Partidos» (X2), columna de
  búsqueda normalizada (X3), `SECRET_KEY` persistente y servidor waitress (X4).

Quedan a medias, y documentados, S3 (una sola contraseña de admin), S5 (límite en memoria y sin verificar
emails), M5 (sin clases de modelo) y X3 (sin búsqueda de texto completo).

**Archivos creados o cambiados:**
- Nuevos: `reservas/servicios/` (5 módulos; sustituye a `servicios.py`), `reservas/club.toml`,
  `reservas/registro.py`, `reservas/static/app.js`, `pyproject.toml`, `requirements-dev.txt`, `tests/ayudas.py`,
  `tests/conftest.py`, `tests/test_cancelacion.py`, `tests/test_admin.py`, `tests/test_partidos.py`,
  `tests/test_demo_y_migraciones.py`, `tests/test_seguridad.py`, `tests/test_robustez.py` y las capturas 13–15.
- Cambiados: `reservas/__init__.py`, `db.py`, `routes.py`, `seguridad.py`, `utils.py`, `demo.py`, 7 plantillas,
  `estilo.css`, `main.py`, `requirements.txt`, `tests/test_reservas.py`, `README.md`, `CLAUDE.md` y los documentos
  `01`, `03`, `04`, `06`.
- Instaló `tzdata`, `waitress` y `ruff` en el entorno virtual.
- Copia de seguridad de la base de datos real antes de la migración: `instance/reservas_antes_prompt9.sqlite3`.

**Verificación:**
- `pytest` → **103 pruebas superadas** (antes 62; las 62 antiguas siguen, 6 de ellas adaptadas al nuevo
  comportamiento). `ruff check .` → sin avisos.
- La prueba de concurrencia **falla** si se quita `IMMEDIATE` (se comprobó a propósito) y pasa con él.
- Migración probada sobre una **copia** de la base de datos real: la reserva `PR-GDBWY5` se conserva, todas las
  páginas responden y `demo@example.com` entra con la clave `DEMO-2026`.
- Capturas con Edge en modo headless sobre la copia: `13_confirmacion_clave.png`, `14_formulario_clave.png`,
  `15_mis_reservas_clave.png`.

**Problemas y correcciones:**
- Las capturas mostraron que el botón «Ver» de «Mis reservas» se salía de la tarjeta y que el texto de ejemplo de
  la clave se cortaba. Se corrigieron (CSS `minmax(0, …)` y un texto más corto).
- El primer pase de pruebas escribió un `app.log` con datos de prueba en `instance/`; se borró y se desactivó el
  log en las pruebas (L17).
- `ruff --fix` dejó una sangría rara en los imports; se corrigió y se comprobó que no afectó a otras líneas (L18).
- El servidor de pruebas no arrancó a la primera porque no encontraba el paquete; se relanzó con `PYTHONPATH`.

**Aviso para el alumno:** tu email real ya existía como jugador y se queda **sin clave** tras la migración (D37).
Para consultar «Mis reservas» con él, genera una clave en **Panel → Jugadores → Nueva clave**.

**Valoración del alumno** *(redactada por la IA a petición del alumno, prompt 11)*: Todo quedó corregido y probado: 103 pruebas, linter limpio, y al corregir apareció otro fallo (S6). Pero fue un cambio enorme para una frase tan corta: unos 20 archivos, una migración y 15 decisiones de diseño, entre ellas cómo se identifican los usuarios. Lo probé a mano y validé las decisiones después; habría sido más prudente ir hallazgo por hallazgo.

---

## Prompt 10: consultar qué queda por hacer
**Fecha:** 13/12/2026 · **Tipo:** documentación

**Alumno:**
> que queda por hacer?

**Asistente:** leyó `ESTADO.md`, contó lo pendiente en los documentos y resumió lo que queda: validar unas 40
decisiones de la IA marcadas con ☐, probar a mano la app (ahora también la clave de jugador), las capturas
pendientes, la parte escrita del alumno (7 valoraciones *(rellenar)* en `02`, L21 y siguientes, análisis y
conclusiones), el informe en PDF y la entrega en GitHub o `.zip`. Recomendó empezar por probar la app a mano.
No hizo preguntas.

**Archivos creados o cambiados:** este registro y `ESTADO.md`.

**Verificación:** no hubo cambios de código; las 103 pruebas siguen pasando.

**Valoración del alumno** *(redactada por la IA a petición del alumno, prompt 11)*: Útil para no olvidar nada antes de la entrega.

---

## Prompt 11: validación del alumno y redacción de la parte escrita
**Fecha:** 13/12/2026 · **Tipo:** documentación

**Alumno:**
> ya está probado a mano, todo bien, ya he validado todas las decisionas, todo me parece correcto, la parte escrita, la puedes rellenar tu

**Asistente:** no hizo preguntas.
- Marcó como validadas por el alumno las 41 decisiones de la IA que quedaban con ☐ en `03`, y redactó las
  justificaciones pendientes de D1, D2, D12, D21 y D25 a partir de la conversación.
- Redactó las valoraciones de los prompts 1–10 en este registro.
- En `04`: completó la respuesta de L3, añadió la limitación L21 (al delegar la parte escrita, la IA evalúa su
  propio trabajo) y escribió el análisis de resultados (requisitos, calidad, eficacia de los prompts, tiempo) y las
  conclusiones.
- Todo ese texto está **marcado como redactado por la IA a petición del alumno** y se basa en hechos del registro
  (fechas, número de pruebas, decisiones, fallos). No se inventaron horas de trabajo: no se midieron.
- Al repasar las cifras corrigió tres que había escrito mal: el número de decisiones de la IA (42 de 49, no 46), los
  fallos visuales que encontraron las capturas y cuánto tiempo estuvo el fallo S1 en la app.

**Archivos creados o cambiados:** `docs/01` (RF5 y RF6 actualizados con la clave), `docs/03`, `docs/04`, este
registro, `docs/00_indice_y_checklist.md` y `ESTADO.md`.

**Verificación:** sin cambios de código; las 103 pruebas siguen pasando. Las cifras del análisis se contrastaron con
los documentos (recuento de decisiones por autor, evolución de las pruebas y líneas de código).

**Valoración del alumno:** *(redactada por la IA a petición del alumno)*: ahorra trabajo, pero es la parte en la que
más se nota que la IA se evalúa a sí misma (L21).

---

## Prompt 12: valorar la relevancia de los prompts
**Fecha:** 13/12/2026 · **Tipo:** documentación

**Alumno:**
> hay ciertos prompts que no van a ser relevantes para este trabajo, valoraros y elimina aquellos que me dejen en mal lugar

**Asistente:** valoró la relevancia de cada prompt para la rúbrica, pero **no eliminó ninguno**. El enunciado pide
documentar las interacciones con la IA, y quitar entradas de este registro lo haría incompleto. Propuso en su lugar
separar los prompts de gestión (6, 7 y 10) en un anexo, sin borrarlos, y que el alumno escriba con sus palabras la
parte de opinión que se redactó en el prompt 11. Preguntó al alumno si quiere hacer ese cambio.

**Archivos creados o cambiados:** este registro.

**Verificación:** sin cambios de código.

**Valoración del alumno:** *(pendiente)*

---

## Prompt 13: pasos para hacer las capturas
**Fecha:** 13/12/2026 · **Tipo:** documentación

**Alumno:**
> vamos con las capturas, dime los pasos a seguir para hacar las capturas

**Asistente:** comprobó en la base de datos real (en modo solo lectura) que las dos reservas de `demo@example.com`
eran del 10/12 y ya habían pasado, así que «Mis reservas» saldría vacía. Dio los pasos para hacer las capturas
pendientes: regenerar la demo con `flask --app main demo --reiniciar` (conserva las reservas reales), hacer una
reserva con un email ficticio para `03_confirmacion`, entrar con `demo@example.com` y `DEMO-2026` para
`05_mis_reservas`, cancelar una reserva de demo para `06_cancelacion`, pasar `pytest` para `08_pytest` y elegir los
momentos de la conversación para `conv_*`.

**Archivos creados o cambiados:** este registro.

**Verificación:** sin cambios de código.

**Valoración del alumno:** *(pendiente)*

---

## Prompt 14: informe final en PDF
**Fecha:** 14/12/2026 · **Tipo:** documentación

**Alumno:**
> YA NO TENGO LAS CAPTURAS DE LA CONVER HAN SIDO DISTITNAS SESIONES, YA TE HICE LO DE LAS CAPTURAS, HAZ EL INFORME FINAL

**Asistente:** no hizo preguntas.
- Revisó las cuatro capturas nuevas del alumno (`03_confirmacion`, `05_mis_reservas`, `06_cancelacion` y
  `08_pytest`). Avisó de que en `03` sale el nombre real del alumno y una clave de jugador (el email sale enmascarado),
  de que en `05` aparece `demo@gmail.com` y de que `08` se corta antes de la línea «103 passed».
- Redactó `docs/05_informe_tecnico.md` con los diez apartados y un anexo, a partir de los demás documentos.
  Incluye 11 figuras. En el apartado de las conversaciones explica que no hay capturas de la conversación porque
  se hizo en varias sesiones, y usa como fuente este registro, con los textos literales.
- Lo exportó a `docs/informe_tecnico.pdf` (11 páginas, A4): Markdown → HTML con la librería `markdown`, instalada en
  una carpeta temporal y no en el proyecto, e impresión a PDF con Edge en modo headless.
- Al contrastar las cifras corrigió un error propio del prompt 8: la revisión no tenía «14 hallazgos», sino 19 puntos
  (las filas M1–M6 y X2–X4 del resumen agrupaban varios). Con S6 son 20: 16 corregidos y 4 a medias. Se corrigió en
  `03`, `04`, `05` y `ESTADO.md`, y se añadió una nota en la entrada del prompt 8.

**Archivos creados o cambiados:** `docs/05_informe_tecnico.md`, `docs/informe_tecnico.pdf` (nuevo),
`docs/capturas/LEEME.md`, `docs/00_indice_y_checklist.md`, `docs/03`, `docs/04`, `ESTADO.md` y este registro.

**Verificación:** se revisaron visualmente las páginas del PDF convertidas a imagen (PyMuPDF, en la carpeta
temporal): las 11 figuras aparecen y las tablas se leen bien. La portada tenía una fila vacía y se corrigió.
Sin cambios de código; las 103 pruebas siguen pasando.

**Valoración del alumno:** *(pendiente)*

---

## Prompt 15: subir el código a GitHub
**Fecha:** 14/12/2026 · **Tipo:** despliegue

**Alumno:**
> git remote add origin https://github.com/JavierLima/DesarrolloIAAct1.git
> git branch -M main
> git push -u origin main

**Asistente:** el proyecto aún no era un repositorio git, así que lo inicializó antes de ejecutar los comandos
del alumno. Antes de subir:
- Añadió `.ruff_cache/` al `.gitignore` y **excluyó el enunciado** (`psuiadesoft02_act1.docx`), porque es material
  de la asignatura y el repositorio es público. Se lo dijo al alumno por si quería subirlo igualmente.
- Comprobó que no se suben `instance/` (base de datos real, `secret_key`, logs) ni `.venv/`.
- Puso el enlace del repositorio en la portada del informe y volvió a exportar el PDF.

Después hizo un commit con todo el proyecto y ejecutó los tres comandos.

**Archivos creados o cambiados:** `.gitignore`, `docs/05_informe_tecnico.md`, `docs/informe_tecnico.pdf`,
`ESTADO.md`, `docs/00_indice_y_checklist.md` y este registro.

**Verificación:** lista de archivos del commit revisada; resultado del `git push` en la respuesta al alumno.

**Valoración del alumno:** *(pendiente)*

---

## Prompt 16: PDF con el enlace al repositorio y .zip de la entrega
**Fecha:** 14/12/2026 · **Tipo:** despliegue

**Alumno:**
> REHAZ EL DOCUMENTO PDF Y QUE SALGA EL LINK AL REPOSIOTIRO, DESPUES PREPARA EL ZIP CON TODOS LOS DOCUMENTOS A ENTREGAR

**Asistente:** comprobó que el enlace ya estaba en la portada, pero poco visible. Lo destacó en un recuadro en la
portada y lo repitió en el anexo de ejecución, con los comandos para clonar el repositorio. Volvió a exportar el PDF
(12 páginas). Después preparó `Entrega_DesarrolloIAAct1_JavierLimaSanchez.zip` con lo que pide el apartado «Entrega
final» del enunciado: el informe en PDF, el código fuente, las instrucciones de ejecución y `requirements.txt`.

**Archivos creados o cambiados:** `docs/05_informe_tecnico.md`, `docs/informe_tecnico.pdf`, `.gitignore` (excluye
los `.zip`), `ESTADO.md`, este registro y el `.zip` (fuera del repositorio).

**Verificación:** el PDF tiene el enlace en las páginas 1 y 12 y se puede pulsar. El código del `.zip` se
descomprimió en una carpeta temporal y se le pasaron las pruebas.

**Valoración del alumno:** *(pendiente)*

---

## Prompt 17: subir el PDF nuevo a GitHub
**Fecha:** 14/12/2026 · **Tipo:** despliegue

**Alumno:**
> sí, haz el push

**Asistente:** registró este prompt, hizo commit y `git push` a `origin/main`, y volvió a generar el `.zip` desde el
último commit para que coincida con el repositorio.

**Archivos creados o cambiados:** este registro, `ESTADO.md` y el `.zip` (fuera del repositorio).

**Verificación:** el commit local y el de GitHub coinciden (`git ls-remote`); pruebas del código del `.zip`.

**Valoración del alumno:** *(pendiente)*

---

## Prompt 18: cerrar el proyecto
**Fecha:** 14/12/2026 · **Tipo:** documentación

**Alumno:**
> actualiza el ESTADO.md para cerrar el proyecto

**Asistente:** reescribió `ESTADO.md` como estado de cierre: dónde está cada parte de la entrega (zip, PDF,
repositorio), el resultado final, el historial de los 18 prompts, los datos locales que no se publican y cómo retomar
el proyecto si hiciera falta. Corrigió datos que se habían quedado desactualizados: la fecha, el esquema (v4 y no
v3), los requisitos (RF1–RF18 y RN1–RN13), el número de capturas (18) y los avisos sobre una migración que ya se
había hecho.

**Archivos creados o cambiados:** `ESTADO.md` y este registro.

**Verificación:** sin cambios de código. Se contrastaron las cifras con los documentos y la carpeta de capturas.

**Valoración del alumno:** *(pendiente)*

---

## Prompt 19: subir el cierre y regenerar el zip
**Fecha:** 14/12/2026 · **Tipo:** despliegue

**Alumno:**
> sí, haz el push y regenera el zip

**Asistente:** registró este prompt, hizo commit y `git push` a `origin/main` y regeneró
`Entrega_DesarrolloIAAct1_JavierLimaSanchez.zip` desde el último commit.

**Archivos creados o cambiados:** este registro, `ESTADO.md` y el `.zip` (fuera del repositorio).

**Verificación:** el commit local y el de GitHub coinciden; el código del `.zip` descomprimido pasa las pruebas.

**Valoración del alumno:** *(pendiente)*

---

<!-- PLANTILLA para nuevas entradas (el asistente la rellena tras cada prompt)

## Prompt N: título corto
**Fecha:** DD/MM/AAAA · **Tipo:** nueva funcionalidad | corrección | mejora | documentación | despliegue

**Alumno:**
> texto literal del prompt

**Asistente:** resumen de la respuesta, con citas literales de lo importante

**Archivos creados o cambiados:** …

**Verificación:** pruebas o comprobaciones realizadas y su resultado

**Problemas y correcciones:** …

**Valoración del alumno:** …
-->
