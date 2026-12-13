# Documentación del proyecto: índice y checklist

## Documentos

| Archivo | Tarea del enunciado | Estado |
|---|---|---|
| [01_definicion_proyecto.md](01_definicion_proyecto.md) | Definición del proyecto | ✔ Actualizado con los prompts 3 (RF9–RF12, RN7), 4 (RN8) y 5 (RF13–RF16, RN9–RN11) |
| [02_registro_interacciones_ia.md](02_registro_interacciones_ia.md) | Interacción con la IA y transcripciones | ✔ 11 prompts registrados, con valoraciones; se actualiza en cada prompt |
| [03_decisiones.md](03_decisiones.md) | Justificar decisiones y cambios | ✔ 49 decisiones, todas validadas |
| [04_limitaciones_y_analisis.md](04_limitaciones_y_analisis.md) | Limitaciones, análisis y conclusiones | ✔ 21 limitaciones reales, análisis de resultados y conclusiones |
| [05_informe_tecnico.md](05_informe_tecnico.md) | Informe técnico | ✔ Completo y exportado a [informe_tecnico.pdf](informe_tecnico.pdf) (11 páginas) |
| [06_revision_critica.md](06_revision_critica.md) | Análisis crítico (revisión del código) | ✔ Hecha en el prompt 8 y corregida en el prompt 9 (con el estado de cada hallazgo) |
| [capturas/](capturas/) | Capturas de la app y de la conversación | ⏳ 11 de la app hechas; faltan las de la conversación |

Para reanudar el trabajo otro día, consulta [`ESTADO.md`](../ESTADO.md) en la raíz del proyecto.

## Checklist de entrega (según el enunciado y la rúbrica)

**Criterio 1: definición del proyecto (20 %)**
- [x] Descripción funcional
- [x] Requisitos mínimos y reglas de negocio, actualizados en cada iteración
- [x] Revisar y validar las decisiones que tomó la IA (`03_decisiones.md`)

**Criterio 2: instrucciones a la IA (25 %)**
- [x] Prompt inicial
- [x] Prompt de mejoras (4 funcionalidades)
- [x] Prompt de corrección de un fallo detectado (prompt 4: dos pistas a la misma hora)
- [x] Un prompt escrito por ti desde cero (prompt 5: puntos y niveles)

**Criterio 3: calidad de la aplicación (25 %)**
- [x] App funcional, con persistencia y 103 pruebas automáticas superadas (y linter sin avisos)
- [x] Datos de demostración
- [x] Probarla a mano (13/12/2026: sin fallos)

**Criterio 4: documentación y análisis crítico (20 %)**
- [x] Registro de interacciones, decisiones y limitaciones actualizados
- [x] Valoraciones de cada prompt y justificaciones (redactadas por la IA a petición del alumno)
- [x] Análisis de resultados y conclusiones (redactados por la IA a petición del alumno)

**Criterio 5: organización y presentación (10 %)**
- [x] Capturas de la app en `docs/capturas/` (las de la conversación no se conservan; el registro literal las sustituye)
- [x] Informe exportado a PDF (`docs/informe_tecnico.pdf`)
- [x] Código en un repositorio público de GitHub: <https://github.com/JavierLima/DesarrolloIAAct1>
- [x] `requirements.txt` e instrucciones de ejecución (`README.md`)

## Sugerencias para completar la entrega

1. ~~Pedir la corrección del fallo de las dos pistas~~ ✔ Hecho en el prompt 4.
2. ~~Escribir un prompt propio~~ ✔ Hecho en el prompt 5 (puntos y niveles). Para afinarlo con un prompt de seguimiento, ideas: que quien crea el partido pueda exigir un **nivel mínimo**; que el admin registre el **resultado** de los partidos y gane más puntos quien gana; o un **ranking** público de jugadores.
3. ~~Pedir una revisión crítica a la IA~~ ✔ Hecho en el prompt 8 (`06_revision_critica.md`) y corregida en el prompt 9.
4. **Hacer capturas de la conversación** en los momentos clave: las preguntas iniciales, el prompt 3 y la corrección del bug.
5. **Al final, en este orden:** rellenar tus valoraciones, pedir que se complete el informe y se exporte a PDF y, por último, subir el código a GitHub.
