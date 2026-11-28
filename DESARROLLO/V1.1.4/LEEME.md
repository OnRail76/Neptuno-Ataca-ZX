# NEPTUNO ATACA V1.1.4 — protección BREAK en multicarga
ZX Spectrum 48K · Tony C. Ware · 2026

Basada exactamente en la V1.1.3 aprobada. El guard anterior esperaba SPACE liberado antes de cada transferencia, pero SA/LD-RET ($053F) vuelve a comprobar SPACE y puede ejecutar RST $08 (error BREAK) al terminar la transferencia. La ROM ERROR_2 usa ERR-SP ($5C3D) para recuperar la pila, por lo que, sin un marco propio, podía regresar al intérprete BASIC.

La llamada residente a LD-BYTES instala un marco temporal de error con retorno local. En caso de RST $08 recupera el control, borra ERR-NR, devuelve carry=0 al cargador y restaura ERR-SP. El flujo existente de error y búsqueda de cinta se mantiene. Si una transferencia se interrumpe puede ser necesario rebobinar o reanudar la cinta según el emulador; el parche no pretende hacer infalible la transferencia física. La llamada ROM $0556 se conserva para compatibilidad con carga rápida. El arranque previo al motor no cambia.

Comparación contra V1.1.3: solo 33 bytes distintos en el bloque residente, en el hueco libre $7E50–$7E6E y la dirección del salto del guard. Los restantes 22 bloques de la cinta principal son idénticos; las cinco cintas tienen checksums correctos. No cambian los símbolos de juego, la reserva de pila, los proyectiles 6×6 de jefes (Y=100–108), mapas, gráficos, sonido ni dificultad.

Pruebas: seis reinicios GAME OVER desde las fases 1 y 2, interrupción tardía en cada uno de los quince bloques residentes, reinicio de la campaña tras morir en fase 2 y abortar el payload de reinicio, recuperación de pila, ERR-SP y carry; 5040 comparaciones gráficas de proyectiles, 480 de enemigos, campaña completa, 300 fotogramas de estrés y arranque. Simulador parcial Z80: la transferencia física y el salto de error ROM se modelan, no certifican Fuse ni hardware real. Validada y aprobada por el autor en emulador.

Construcción: cd FUENTES; python3 pack.py. Requiere NumPy y Pillow. Registros en PRUEBAS.
