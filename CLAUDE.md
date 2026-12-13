# Instrucciones para el asistente

Proyecto de la *Actividad 1: Desarrollo de aplicaciones con asistentes de IA*. El alumno no escribe código: todo
cambio lo hace el asistente. Por eso el proceso **debe quedar documentado**.

## Al empezar y al terminar una sesión
Lee `ESTADO.md` al empezar para saber en qué punto está el proyecto. Al terminar, o cuando el alumno lo pida,
actualízalo: lo hecho, lo que falta y los avisos.

## Norma obligatoria: documentar cada prompt
Tras responder a **cada** prompt del alumno, actualiza `docs/02_registro_interacciones_ia.md` con una entrada nueva.
Usa la plantilla que hay al final del archivo:
- el prompt del alumno copiado **literal** (incluidas sus erratas);
- un resumen de tu respuesta, citando literalmente las preguntas que hiciste y las opciones que ofreciste;
- los archivos creados o cambiados, la verificación hecha (pruebas o capturas) y los problemas que surgieron.

Además:
- `docs/03_decisiones.md`: añade cada decisión de diseño, indicando si la tomó el alumno (A) o la IA. Las de la IA se marcan como «☐» (sin validar).
- `docs/04_limitaciones_y_analisis.md`: anota las limitaciones o errores reales que aparezcan. No inventes nada.
- `docs/00_indice_y_checklist.md`: actualiza el estado de la entrega.
- Responde siempre en español.

## Proyecto
- Flask + SQLite. Arranque: `python main.py`. Pruebas: `.venv/Scripts/python.exe -m pytest`.
- La lógica de negocio está en el paquete `reservas/servicios/` (comun, reservas, partidos, jugadores, informes);
  las rutas, en `reservas/routes.py`. La configuración del club, en `reservas/club.toml`.
- Ejecuta las pruebas después de cada cambio de código, y el linter: `.venv/Scripts/ruff.exe check .`
- Toda escritura en la base de datos va dentro de `transaccion(db)` (conexión en modo autocommit).
- Un cambio de esquema es una migración nueva en `MIGRACIONES` (`reservas/db.py`); no edites las anteriores.
