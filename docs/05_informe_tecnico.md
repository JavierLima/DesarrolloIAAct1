# Informe técnico: desarrollo de una aplicación web con un asistente de IA

- **Actividad:** Actividad 1: Desarrollo de aplicaciones con asistentes de programación basados en IA
- **Alumno:** Javier Lima Sanchez
- **Fecha:** 14 de diciembre de 2026
- **Aplicación:** Club Pádel Ribera, sistema de reservas de pistas
- **Asistente:** Claude Code (modelo Claude Opus 5.5), en el terminal de PyCharm
- **Código fuente:** repositorio público en GitHub (también incluido en el `.zip` de la entrega)

> **Repositorio:** [https://github.com/JavierLima/DesarrolloIAAct1](https://github.com/JavierLima/DesarrolloIAAct1)

---

## 1. Descripción del proyecto

**Club Pádel Ribera** es una aplicación web para reservar pistas de pádel en un club deportivo ficticio. Los
jugadores consultan la disponibilidad en una cuadrícula (pistas × medias horas), reservan sin registrarse y
reciben un código de reserva. El personal del club tiene un panel de administración con contraseña.

Toda la aplicación la ha generado el asistente de IA a partir de las instrucciones del alumno, **sin escribir código
a mano**. El trabajo del alumno consistió en decidir qué pedir, probar la aplicación, revisar los resultados y
validar las decisiones del asistente.

| Rol | Qué puede hacer |
|---|---|
| Jugador | Ver la disponibilidad, reservar 60 o 90 min, abrir su reserva como partido para que se apunten otros, apuntarse a partidos, ver su nivel y sus reservas y cancelarlas, todo protegido con su clave de jugador |
| Administrador | Ver y buscar reservas, cancelar cualquiera, exportar a CSV, ver estadísticas y el gráfico semanal, gestionar puntos y niveles de los jugadores y generarles una clave nueva |

## 2. Requisitos

La definición completa está en `docs/01_definicion_proyecto.md`. La redactó el asistente en el prompt 1 y se fue
ampliando en cada iteración: **18 requisitos funcionales y 13 reglas de negocio**.

| Iteración | Requisitos funcionales | Reglas de negocio |
|---|---|---|
| Prompt 1 (inicial) | RF1–RF8: cuadrícula de disponibilidad, navegación por días, reservar, código de reserva, «Mis reservas», cancelar, panel de administración, persistencia en SQLite | RN1–RN6: sin solapes en una pista, nada en el pasado, máximo 14 días de antelación, 2 reservas por email y día, cancelación hasta 2 h antes, datos válidos |
| Prompt 3 (mejoras) | RF9–RF12: buscador, exportación a CSV, gráfico semanal, datos de demostración | RN7: ninguna reserva termina después del cierre |
| Prompt 4 (corrección) | — | RN8: una persona no puede estar en dos pistas a la vez |
| Prompt 5 (propio) | RF13–RF16: partidos abiertos, puntos y niveles, filtro por nivel, gestión de jugadores | RN9–RN11: 4 plazas por partido, puntos solo por partidos jugados, límites de los ajustes |
| Prompt 9 (revisión) | RF17–RF18: clave de jugador y registro de actividad | RN12–RN13: identidad con clave y límites de intentos |

**Requisitos no funcionales:** Python 3.12, Flask y SQLite; interfaz propia y responsive sin CDN; protección CSRF,
SQL parametrizado, cabeceras de seguridad y claves guardadas como hash; pruebas automáticas con `pytest` y linter
`ruff`; arranque con `python main.py`.

**Fuera de alcance:** pagos, cuentas con contraseña, envío de emails y reservas recurrentes.

## 3. Metodología: cómo se trabajó con la IA

- **Herramienta:** Claude Code, en el terminal integrado de PyCharm (Windows 10). El asistente lee el proyecto,
  escribe el código, lo ejecuta, pasa las pruebas y hace capturas de pantalla con un navegador sin ventana.
- **Norma:** el alumno no escribe código. Todo cambio se pide en lenguaje natural.
- **Ciclo de trabajo:** prompt → código → pruebas automáticas → capturas → revisión → siguiente prompt.
- **Documentación continua:** desde el prompt 2, el archivo `CLAUDE.md` obliga al asistente a registrar cada prompt
  (texto literal, respuesta, archivos, verificación y problemas) en `docs/02_registro_interacciones_ia.md`, y a anotar
  las decisiones y las limitaciones. Con `ESTADO.md` el trabajo se retomó días después sin volver a explicar nada.
- **Calendario:** 14 prompts en 5 días (8, 9, 10, 13 y 14 de diciembre de 2026).

| Prompt | Fecha | Tipo | Contenido |
|---|---|---|---|
| 1 | 08/12 | Inicial | Elección de la app (reservas) y la tecnología (Flask); primera versión completa |
| 2 | 08/12 | Documentación | Estructura de `docs/` y norma de registro |
| 3 | 08/12 | Mejoras | Datos de demo, buscador y CSV, reservas de 90 min, gráfico semanal |
| 4 | 08/12 | Corrección | Una persona no puede reservar dos pistas a la vez |
| 5 | 09/12 | Prompt propio | Puntos y niveles por jugador, partidos abiertos filtrables por nivel |
| 6 | 10/12 | Gestión | Archivo de estado para retomar el trabajo |
| 7 | 13/12 | Gestión | Qué queda por hacer |
| 8 | 13/12 | Revisión | Revisión crítica: seguridad, mantenibilidad, errores y escalabilidad |
| 9 | 13/12 | Corrección | Corrección de todos los hallazgos de la revisión |
| 10 | 13/12 | Gestión | Qué queda por hacer |
| 11 | 13/12 | Documentación | Validación de las decisiones por el alumno; la IA redacta la parte escrita |
| 12 | 13/12 | Documentación | Valorar la relevancia de los prompts |
| 13 | 13/12 | Documentación | Pasos para hacer las capturas |
| 14 | 14/12 | Documentación | Este informe y su exportación a PDF |

## 4. Arquitectura y tecnologías

- **Tecnologías:** Python 3.12, Flask 3, SQLite (módulo `sqlite3`, sin ORM), plantillas Jinja2, HTML y CSS propios y
  un pequeño archivo JavaScript. Servidor de producción `waitress`.
- **Capas:** la lógica de negocio no depende de Flask y se prueba por separado.

```
main.py              Punto de entrada (desarrollo o --produccion)
reservas/
  club.toml          Configuración del club: pistas, horario, plazos, niveles
  servicios/         Lógica de negocio: comun, reservas, partidos, jugadores, informes
  routes.py          Rutas públicas y del panel
  db.py              Conexión SQLite y migraciones numeradas del esquema (versión 4)
  seguridad.py       CSRF, acceso al panel, límites de intentos, cabeceras
  registro.py        Logs de errores y de auditoría
  demo.py            Datos de demostración
  templates/, static/
tests/               103 pruebas, por temas
```

**Modelo de datos.** La tabla `reservas` guarda la hora de inicio en minutos y la duración (60 o 90). La tabla
`ocupaciones` tiene una fila por cada media hora ocupada, con clave primaria `(pista, fecha, minuto)`: así **la propia
base de datos impide dos reservas solapadas en la misma pista**. Las tablas `jugadores` (con el hash de la clave),
`participantes` y `ajustes_puntos` sostienen los partidos y los niveles.

**Concurrencia.** Cada operación que escribe comprueba las reglas y escribe dentro de una misma transacción
`BEGIN IMMEDIATE`. Dos peticiones simultáneas no pueden saltarse las reglas.

## 5. Capturas de la aplicación funcionando

![Figura 1. Cuadrícula de disponibilidad con reservas de 60 y 90 min y partidos abiertos](capturas/08b_cuadricula_partidos.png)

![Figura 2. Formulario de reserva, con la clave de jugador para emails ya registrados](capturas/14_formulario_clave.png)

![Figura 3. Confirmación de la primera reserva de un email: código de reserva y clave de jugador](capturas/03_confirmacion.png)

![Figura 4. Error de validación: la misma persona no puede reservar dos pistas a la vez (RN8)](capturas/04_error_dos_pistas.png)

![Figura 5. «Mis reservas»: el nivel del jugador, identificado con email y clave](capturas/05_mis_reservas.png)

![Figura 6. Cancelación: la franja vuelve a quedar libre](capturas/06_cancelacion.png)

![Figura 7. Panel de administración: indicadores, gráfico de ocupación semanal y reservas del día](capturas/07_admin.png)

![Figura 8. Buscador del panel: «alvaro» encuentra a «Álvaro», sin tildes ni mayúsculas](capturas/07b_admin_busqueda.png)

![Figura 9. Partidos abiertos, con su nivel medio y las plazas libres](capturas/09_partidos.png)

![Figura 10. Panel de jugadores: ranking, puntos y subida de nivel](capturas/12_admin_jugadores.png)

![Figura 11. Las 103 pruebas automáticas con pytest](capturas/08_pytest.png)

## 6. Extractos relevantes de las conversaciones con la IA

La conversación con el asistente se hizo en varias sesiones del terminal y no se conservan capturas de pantalla de
ella. Como fuente se usa el registro de `docs/02_registro_interacciones_ia.md`, que el asistente actualizó **tras cada
prompt** con el texto literal del alumno (con sus erratas) y citas de sus respuestas.

**Prompt 1: el asistente pregunta en vez de suponer.** Ante el prompt *«hola, mira el proyecto vamos a hacer la
actividad»*, el asistente leyó el enunciado y planteó dos preguntas con opciones:

> **¿Qué aplicación quieres construir?** Gestor de tareas (recomendada) · App de reservas · Visualizador de una API pública
> **¿Con qué tecnología la hacemos?** Python + Flask (recomendada) · Python + FastAPI · Python + Streamlit

El alumno eligió la app de reservas y Flask. El resto (el club de pádel, las 3 pistas, los horarios) lo decidió el
asistente por su cuenta.

**Prompt 3: mejoras que obligan a rediseñar.** De las cuatro mejoras pedidas, el asistente vio que las reservas de
90 minutos afectaban al diseño: *«con franjas de 1 hora, una reserva de 90 minutos no encaja. Paso la cuadrícula a
medias horas y guardo las franjas que ocupa cada reserva en una tabla aparte. Así la base de datos sigue impidiendo
las dobles reservas»*. Al verificar su trabajo encontró siete problemas y los corrigió, y descubrió un fallo de lógica
que dejó para que lo decidiera el alumno: una misma persona podía reservar dos pistas a la vez.

**Prompt 4: corrección con un prompt mínimo.** Con *«corrige lo de las dos pistas a la misma hora»* bastó, porque el
contexto estaba en la conversación. Antes de regenerar los datos de demo, el asistente vio que había una reserva real
del alumno y cambió el comando para no borrarla: *«borrará solo las reservas de demostración (`@example.com`) y
conservará la tuya»*.

**Prompt 5: el prompt propio del alumno.** *«añade un sistema de puntaje por usuario […] y poder filtrar esos partidos
por nivel, el panel de administracion debe permitir a los admins subir el nivel de jugadores a mano»*. La app no tenía
partidos con varios jugadores, así que el asistente creó los «partidos abiertos» sin preguntar, junto con otras ocho
decisiones de diseño que explicó y que el alumno validó después.

**Prompt 8: la revisión crítica.** Al pedir una revisión de seguridad, mantenibilidad, errores y escalabilidad,
el asistente encontró 19 problemas en las cuatro áreas. El más grave (S1) lo verificó con un script: *«basta el email de otra persona para
cancelar sus reservas»*, porque «Mis reservas» mostraba los códigos a quien escribiera cualquier email. Además, la
documentación anterior, escrita por el propio asistente, describía mal este riesgo.

**Prompt 9: corregir todo.** Con *«sí, corrige todas los puntos que has encontrado»*, el asistente rehízo la seguridad
(clave de jugador), las transacciones, la estructura del código y la escalabilidad: unos 20 archivos y 15 decisiones
de diseño. Al quitar el JavaScript en línea encontró un fallo nuevo (S6, un XSS en el panel), que comprobó con el
código antiguo antes de corregirlo.

## 7. Decisiones y cambios solicitados

Se registraron **49 decisiones** (`docs/03_decisiones.md`): el alumno tomó 6, una fue conjunta y **la IA tomó 42 por
su cuenta**, que el alumno validó todas tras probar la aplicación. Las más relevantes:

| # | Decisión | Quién |
|---|---|---|
| D1–D2 | App de reservas con Python y Flask | Alumno |
| D3 | Club de pádel ficticio con 3 pistas | IA |
| D13–D15 | Cuadrícula de medias horas y tabla `ocupaciones` para reservas de 90 min | IA |
| D21 | Una persona no puede estar en dos pistas a la vez | Alumno |
| D25 | Sistema de puntos y niveles | Alumno |
| D26 | «Partidos abiertos» para que la petición de niveles tuviera sentido | IA |
| D35 | Clave de jugador en lugar de cuentas con contraseña o verificación por email | IA |
| D42 | Transacciones `BEGIN IMMEDIATE` y modo WAL en SQLite | IA |
| D49 | Corregir todos los hallazgos de la revisión en un solo prompt | Alumno |

**Cambios solicitados:** los cuatro de la tabla de requisitos (mejoras, corrección del fallo, prompt propio y
corrección de la revisión), más la revisión crítica.

## 8. Limitaciones encontradas

**Al trabajar con la IA** (21 observaciones en `docs/04_limitaciones_y_analisis.md`). Las principales:

- **Decide sola cuando el prompt no lo hace** (L1, L7, L12, L20). Los prompts abiertos dieron buenos resultados, pero
  con muchas decisiones que el alumno no había pedido.
- **Genera mucho código de golpe** (L3): unas 900 líneas en la primera iteración, difíciles de revisar.
- **Comete errores**, aunque casi todos los detectaron sus propias pruebas (L4–L6) y capturas (L2, L13).
- **Sus propias afirmaciones también fallan:** documentó mal un fallo de seguridad (L15) y no vio un XSS hasta que
  cambió el código (L16).
- **Las pruebas no bastan:** que pasen no demuestra que detecten los fallos (L19), ni ven los problemas visuales.
- **Al delegar la parte escrita, la IA se evalúa a sí misma** (L21).

**De la aplicación** (prototipo):

- No se envían emails, así que no se verifica que un email sea de quien lo usa.
- Una sola contraseña de administración, compartida.
- Los límites de intentos están en memoria (un solo servidor).
- SQLite admite un solo escritor a la vez: vale para un club, no para muchos.

## 9. Análisis de resultados

**Cumplimiento.** Se cumplen los 18 requisitos y las 13 reglas de negocio. Se comprobaron con las pruebas
automáticas, las capturas y una prueba manual del alumno sin fallos.

| Indicador | Resultado |
|---|---|
| Pruebas automáticas | **103 superadas**; evolución 21 → 40 → 48 → 62 → 103 |
| Linter | `ruff` (estilo, errores probables y seguridad): sin avisos |
| Tamaño | ~2 300 líneas de Python, ~1 000 de plantillas/CSS/JS y ~1 100 de pruebas |
| Revisión crítica | 20 puntos (19 de la revisión y 1 encontrado al corregir): 16 corregidos y 4 a medias, documentados |

**Eficacia de los prompts.** Los prompts **concretos** (mejoras, corrección, revisión) dieron el resultado esperado
a la primera. Los **abiertos** (inicial, prompt propio, «corrige todos») también funcionaron, pero dejando en manos
de la IA decisiones importantes que hubo que validar después.

**Dato clave:** con 62 pruebas superadas, la aplicación tenía un fallo grave de seguridad (S1) desde el prompt 1. Solo
apareció al pedir una revisión crítica expresamente.

**Tiempo y esfuerzo.** 14 prompts en 5 días, sin escribir código. No se midieron las horas. El esfuerzo del alumno se
dedicó a decidir, probar, revisar y validar.

## 10. Conclusiones

1. La IA genera código funcional y probado con mucha rapidez, sobre todo cuando verifica su propio trabajo.
2. **Que funcione no significa que esté bien:** la seguridad hay que revisarla de forma explícita y pronto.
3. Cuanto más abierto es el prompt, más decide la IA. Hay que describir el resultado esperado o pedirle que pregunte.
4. Documentar cada prompt sobre la marcha permitió retomar el trabajo y reconstruir el proceso para este informe.
5. El papel del desarrollador pasa de programar a supervisar: decidir, probar, revisar y validar.

**Qué se haría distinto:** pedir la revisión de seguridad tras la primera versión, detallar más los prompts de
funcionalidades nuevas y corregir los hallazgos de uno en uno.

*Nota: las valoraciones, el análisis y las conclusiones de los documentos de `docs/` los redactó el asistente a
petición del alumno (prompt 11), a partir de los hechos del registro, y el alumno los dio por buenos.*

## Anexo: instrucciones de ejecución

**Código fuente:** [https://github.com/JavierLima/DesarrolloIAAct1](https://github.com/JavierLima/DesarrolloIAAct1)
(también en la carpeta `codigo/` del `.zip` de la entrega).

```
git clone https://github.com/JavierLima/DesarrolloIAAct1.git
cd DesarrolloIAAct1
```

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py                      # http://127.0.0.1:5000
.venv\Scripts\python.exe -m pytest  # 103 pruebas
```

- Panel de administración: `/admin`, contraseña `admin123` (configurable con `ADMIN_PASSWORD`).
- Usuario de demostración: `demo@example.com`, clave de jugador `DEMO-2026`.
- Producción: `python main.py --produccion` (exige definir `ADMIN_PASSWORD`).
- Más detalle en `README.md`. Documentación del proceso en `docs/`.
