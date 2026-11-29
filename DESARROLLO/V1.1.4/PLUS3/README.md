# NEPTUNO ATACA V1.1.4 — edición en disco para ZX Spectrum +3

Cargador nativo +3DOS con datos de multicarga comprimidos sin pérdida mediante el códec de GRIT ENGINE. Un único archivo de datos abierto durante la partida. Se conservan las cinco fases, los gráficos, el sonido y la jugabilidad. Disco de una cara, 40 pistas. Aprobado por el autor en emulador; sin certificación en hardware físico.

## Uso

Seleccionar ZX Spectrum +3, insertar el DSK en la unidad A y elegir LOADER. No es necesario rebobinar al reiniciar.

## Reconstrucción

Desde esta carpeta, con Python 3 y Pillow, usar los fuentes oficiales V1.1.4 de la carpeta hermana `FUENTES`:

```sh
python3 make_fast.py
python3 test_fast.py
```

También se admiten dos argumentos: ruta a FUENTES y directorio de salida. Los resultados se guardan por defecto en `build/`. Las pruebas simulan las llamadas +3DOS; no constituyen una prueba de hardware real. SHA-256 del DSK aprobado: `3d6e6eb3e7363ce716383c14e3f09f37c28c03cdc46dc1addd9af4a6a6f0131c`.
