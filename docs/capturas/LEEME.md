# Capturas

Guarda aquí las capturas con un número delante para que se ordenen solas:

- `01_disponibilidad.png`, `02_formulario.png`, `03_confirmacion.png`, `04_error_validacion.png`,
  `05_mis_reservas.png`, `06_cancelacion.png`, `07_admin.png`, `08_pytest.png`
- `conv_01_preguntas_iniciales.png`, `conv_02_...png`: capturas de la conversación con la IA

## Ya generadas por el asistente (prompt 3)
- `01_disponibilidad.png`: cuadrícula de medias horas con reservas de 60 y 90 min
- `02_formulario.png`: formulario con la opción de 90 min desactivada porque no cabe
- `07_admin.png`: panel con indicadores, gráfico semanal y reservas del día
- `04_error_dos_pistas.png` (prompt 4): mensaje al intentar reservar dos pistas a la misma hora
- `07b_admin_busqueda.png`: búsqueda «alvaro» que encuentra a «Álvaro» (ignora la tilde)

## Prompt 5: puntos, niveles y partidos abiertos
- `08b_cuadricula_partidos.png`: cuadrícula con celdas amarillas «Busca N jugadores»
- `09_partidos.png`: lista de partidos abiertos con su nivel medio y las plazas libres
- `09b_partidos_filtro.png`: la misma lista filtrada por nivel «Avanzado»
- `10_unirse.png`: página para apuntarse a un partido
- `11_mis_reservas_nivel.png`: «Mis reservas» con el nivel, la barra de progreso y los partidos
- `12_admin_jugadores.png`: panel de jugadores tras asignar 260 puntos a una jugadora nueva

## Prompt 9: clave de jugador (hechas sobre una copia de la base de datos, con un email ficticio)
- `13_confirmacion_clave.png`: confirmación de la primera reserva de un email, con su clave de jugador
- `14_formulario_clave.png`: formulario de reserva con el campo «Clave de jugador»
- `15_mis_reservas_clave.png`: «Mis reservas» pide email y clave

## Hechas por el alumno (14/12/2026)
- `03_confirmacion.png`: confirmación de una reserva con la clave de jugador
- `05_mis_reservas.png`: «Mis reservas» con `demo@example.com`
- `06_cancelacion.png`: mensaje de reserva cancelada y la franja libre
- `08_pytest.png`: terminal con `pytest` y las 103 pruebas recogidas

## Capturas de la conversación
No se conservan: la conversación se hizo en varias sesiones del terminal. El informe usa como fuente
`docs/02_registro_interacciones_ia.md`, que recoge cada prompt con su texto literal.
