# Estado del proyecto (para reanudar)

**Última actualización:** 13/12/2026, tras el prompt 17 (repositorio al día y .zip de entrega).
**Actividad:** *Actividad 1: Desarrollo de aplicaciones con asistentes de IA* (enunciado en `psuiadesoft02_act1.docx`).

## Cómo reanudar

1. Abre el proyecto y activa el entorno: `.venv\Scripts\activate`.
2. Comprueba que todo funciona: `.venv/Scripts/python.exe -m pytest` → deben salir **103 pruebas superadas**. Linter: `.venv/Scripts/ruff.exe check .`
3. Arranca la app: `python main.py` y abre <http://127.0.0.1:5000>. El panel está en `/admin` (contraseña `admin123`).
   Para probar como usuario, usa el email `demo@example.com` con la clave de jugador `DEMO-2026`.
4. Al asistente basta con decirle: *«Lee ESTADO.md y seguimos»*. Las normas de trabajo están en `CLAUDE.md`:
   documentar cada prompt en `docs/02_registro_interacciones_ia.md` y responder en español.

## Qué está hecho

**Aplicación:** reservas de pistas de pádel con Flask + SQLite (esquema v3).

| Prompt | Qué se hizo |
|---|---|
| 1 | Elección de la app (reservas) y la tecnología (Flask). Primera versión: cuadrícula, reservar, mis reservas, cancelar, panel de admin y pruebas. |
| 2 | Carpeta `docs/` con la definición, el registro de prompts, las decisiones, las limitaciones y el borrador del informe. |
| 3 | Datos de demo, buscador y exportación CSV en el panel, reservas de 60 o 90 min y gráfico de ocupación semanal. |
| 4 | Corrección: una persona no puede tener dos reservas a la misma hora en pistas distintas. |
| 5 | *(Prompt propio del alumno)* Puntos y niveles por jugador, partidos abiertos filtrables por nivel y página **Jugadores** en el panel para asignar puntos y subir de nivel. |
| 6 | Este archivo de estado. |
| 7 | Consulta de lo que queda por hacer. |
| 8 | Revisión crítica del código: `docs/06_revision_critica.md` (19 puntos; S1 grave: se cancelan reservas ajenas con solo el email). |
| 9 | Corrección de todos los hallazgos (y de uno nuevo, S6: XSS en el panel): clave de jugador, límites de intentos, transacciones, logs, `servicios/` en módulos, `club.toml`, migraciones numeradas, waitress. Esquema v4. |
| 10 | Consulta de lo que queda por hacer. |
| 11 | El alumno probó la app y validó las decisiones; la IA redactó las valoraciones, el análisis y las conclusiones. |
| 12–13 | Relevancia de los prompts (no se borró ninguno) y pasos para las capturas. |
| 14 | Informe final: `docs/05_informe_tecnico.md` y `docs/informe_tecnico.pdf`. |
| 15 | Código subido a <https://github.com/JavierLima/DesarrolloIAAct1> (sin `instance/` ni el enunciado). |
| 16 | Enlace destacado en el PDF y `Entrega_DesarrolloIAAct1_JavierLimaSanchez.zip` en la raíz del proyecto. |

**Documentación (`docs/`):** al día hasta el prompt 17.
- `01`: requisitos RF1–RF16 y reglas RN1–RN11.
- `02`: los 17 prompts registrados con el texto literal.
- `03`: decisiones D1–D49.
- `04`: limitaciones L1–L21, análisis y conclusiones.
- `06`: revisión crítica del código y estado de cada hallazgo tras el prompt 9.
- `capturas/`: 11 capturas de la app.

**Datos:** la base de datos real (`instance/reservas.sqlite3`) tiene los datos de demo y **una reserva real tuya
(`PR-GDBWY5`)**. `flask --app main demo --reiniciar` regenera la demo sin tocarla.

## Qué falta (por orden)

1. **Entregar** `Entrega_DesarrolloIAAct1_JavierLimaSanchez.zip` (raíz del proyecto) o el PDF y el enlace del repositorio.
2. *(Opcional)* Repetir `08_pytest.png` para que se vea la línea final «103 passed».
3. Si se cambia algo más, hacer commit y `git push` para que el repositorio quede al día.

El checklist completo de la rúbrica está en `docs/00_indice_y_checklist.md`.

## Avisos

- **Tu email real no tiene clave de jugador** (la migración al esquema v4 no la da a los jugadores antiguos). Para usar
  «Mis reservas» con él: entra en el panel → **Jugadores** → **Nueva clave**.
- La primera vez que arranques la app, la base de datos real se migrará sola a la versión 4 (probado sobre una copia).
  La base de datos de antes está guardada en `instance/reservas_antes_prompt9.sqlite3`, por si hiciera falta volver atrás.
- Se crean dos archivos nuevos en `instance/`: `secret_key` y `app.log`. No los subas a GitHub (`instance/` ya está
  en `.gitignore`).

- Si cambias el código con la app arrancada, reiníciala para que cargue los cambios.
- Las capturas del informe no deben mostrar tu email real. Hazlas con `demo@example.com` o con los datos de demo.
- Antes de subir a GitHub, comprueba que no se sube `instance/` (contiene tu reserva real). Ya está en
  `.gitignore`.
