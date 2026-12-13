# Estado del proyecto: CERRADO

**Cierre:** 14/12/2026, tras el prompt 19.
**Actividad:** *Actividad 1: Desarrollo de aplicaciones con asistentes de IA* (enunciado en `psuiadesoft02_act1.docx`,
que no se publica).

## Entrega

| Qué | Dónde |
|---|---|
| Paquete de entrega | `Entrega_DesarrolloIAAct1_JavierLimaSanchez.zip`, en la raíz del proyecto (no se sube a GitHub) |
| Informe final (PDF, 12 páginas) | `docs/informe_tecnico.pdf`; dentro del zip, `Informe_tecnico_JavierLimaSanchez.pdf` |
| Código fuente | <https://github.com/JavierLima/DesarrolloIAAct1> (rama `main`); dentro del zip, `codigo/` |
| Instrucciones y dependencias | `README.md` y `requirements.txt` |

Todos los puntos del checklist de la rúbrica (`docs/00_indice_y_checklist.md`) están cumplidos. Lo único que queda es
**entregar** el zip, o bien el PDF y el enlace del repositorio.

## Resultado final

- **Aplicación:** reservas de pistas de pádel con Flask + SQLite (esquema v4): cuadrícula de disponibilidad, reservas
  de 60 o 90 min, partidos abiertos, puntos y niveles, clave de jugador y panel de administración con buscador, CSV,
  gráfico semanal y gestión de jugadores.
- **Calidad:** 103 pruebas superadas y `ruff` sin avisos. Revisión crítica con 20 puntos: 16 corregidos y 4 a medias,
  documentados en `docs/06_revision_critica.md`.
- **Documentación (`docs/`):**
  - `01`: requisitos RF1–RF18 y reglas RN1–RN13.
  - `02`: los 19 prompts, con su texto literal.
  - `03`: decisiones D1–D49, todas validadas.
  - `04`: limitaciones L1–L21, análisis de resultados y conclusiones.
  - `05`: el informe.
  - `06`: la revisión crítica.
  - `capturas/`: 18 capturas de la app. Las de la conversación no se conservan; el registro literal de `02` las sustituye.

## Historial de prompts

| Prompt | Qué se hizo |
|---|---|
| 1 | Elección de la app (reservas) y la tecnología (Flask). Primera versión con pruebas. |
| 2 | Carpeta `docs/` y norma de documentar cada prompt (`CLAUDE.md`). |
| 3 | Datos de demo, buscador y CSV, reservas de 90 min y gráfico semanal. |
| 4 | Corrección: una persona no puede estar en dos pistas a la vez. |
| 5 | *(Prompt propio del alumno)* Puntos y niveles, partidos abiertos filtrables por nivel y página de jugadores. |
| 6 | Este archivo de estado. |
| 7, 10 | Consultas de lo que quedaba por hacer. |
| 8 | Revisión crítica del código (S1 grave: cancelar reservas ajenas con solo el email). |
| 9 | Corrección de los hallazgos, y de uno nuevo (S6: XSS en el panel). Esquema v4. |
| 11 | El alumno probó la app y validó las decisiones; la IA redactó la parte escrita. |
| 12–13 | Relevancia de los prompts (no se borró ninguno) y pasos para las capturas. |
| 14 | Informe final en Markdown y PDF. |
| 15 | Código subido a GitHub. |
| 16 | Enlace al repositorio destacado en el PDF y `.zip` de entrega. |
| 17 | Push del PDF nuevo; zip regenerado desde el último commit. |
| 18 | Cierre del proyecto (este archivo). |
| 19 | Push del cierre y zip de entrega regenerado. |

## Datos locales (no están en GitHub ni en el zip)

- `instance/reservas.sqlite3`: base de datos real, con los datos de demo y una reserva tuya (`PR-GDBWY5`).
- `instance/reservas_antes_prompt9.sqlite3`: copia de la base de datos de antes del esquema v4.
- `instance/secret_key` y `instance/app.log`: clave de sesión y registro de actividad.
- Tu email real no tiene clave de jugador. Si la necesitas: panel → **Jugadores** → **Nueva clave**.

## Si hubiera que retomarlo

1. Activa el entorno (`.venv\Scripts\activate`) y comprueba que salen 103 pruebas con `.venv/Scripts/python.exe -m pytest`.
2. Arranca la app con `python main.py` y abre <http://127.0.0.1:5000>. El panel está en `/admin` (contraseña
   `admin123`) y el usuario de demo es `demo@example.com` con la clave `DEMO-2026`.
3. Dile al asistente: *«Lee ESTADO.md y seguimos»*. Las normas están en `CLAUDE.md`.
4. Ideas pendientes, opcionales: nivel mínimo en los partidos, registrar ganadores, ranking público, una cuenta por
   administrador (S3) y verificación de emails (S5).
5. Tras cualquier cambio: commit, `git push` y regenerar el zip, para que el repositorio y la entrega coincidan.
