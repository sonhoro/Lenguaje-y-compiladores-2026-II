# Benchmark de procesamiento intensivo

Este directorio implementa la **criba de Eratóstenes** en Python, R y Rust. Los tres programas reciben el mismo límite `N` y cuentan los números primos entre 2 y `N`, inclusive. Se usa el mismo algoritmo iterativo en las tres implementaciones para hacer comparables la carga y el resultado.

## Requisitos

- Python 3.10 o posterior.
- R para Windows, accesible mediante la instalación local `TEMA 2/tools/R/R-4.6.2`, o `Rscript` en `PATH` con su `Rterm.exe` asociado.
- Rust con el target anfitrión instalado. La configuración local preparada para esta carpeta usa Rust GNU, MinGW-w64 y las rutas de `TEMA 2/tools`.
- En Windows, el ejecutor crea temporalmente una unidad `SUBST` sin espacios para evitar el problema del enlazador GNU con rutas que contienen espacios. La unidad se desmonta al terminar.

No se requieren paquetes de Python ni crates externos.

## Ejecutar

Desde la raíz del repositorio:

```powershell
python ".\TEMA 2\Codigo\Benchmark\run_benchmark.py" --limit 1000000 --runs 5 --warmups 1
```

`--limit` establece `N` y acepta valores entre 2 y 10 000 000; `--runs` es el número de mediciones por lenguaje y `--warmups` el número de ejecuciones de calentamiento que se descartan. El ejecutor compila Rust una vez en modo `release`, verifica cada salida y rota el orden de los lenguajes entre repeticiones. La duración medida incluye el inicio del proceso y la ejecución del algoritmo, pero no la compilación de Rust.

El resumen se muestra en consola y se guarda en `TEMA 2/Informe/benchmark_results.csv`. El CSV incluye versiones, configuración del equipo, media y desviación estándar del tiempo, y la mayor memoria pico observada. La memoria se obtiene del contador de pico de Windows o de `VmHWM` en Linux; no se sustituye por una estimación si el sistema no permite medirla. En Windows, R se ejecuta mediante `Rterm.exe` directamente (en vez del lanzador `Rscript.exe`) para que la medición abarque el proceso que ejecuta el algoritmo; si no está disponible, el ejecutor informa el error en vez de presentar una medición subestimada.

## Algoritmo y validación

Cada implementación inicializa una marca por entero, descarta 0 y 1, y para cada primo `p` marca sus múltiplos a partir de `p²`. Luego cuenta las marcas que permanecen. Para los límites más comunes se valida además contra valores conocidos de la función contadora de primos:

| `N` | Primos hasta `N` |
|---:|---:|
| 1 000 000 | 78 498 |
| 5 000 000 | 348 513 |
| 10 000 000 | 664 579 |

Las representaciones de memoria no son idénticas entre lenguajes y el tiempo incluye el costo de iniciar cada intérprete o ejecutable. Por ello, las cifras describen estas implementaciones y este equipo; no deben interpretarse como una clasificación universal de los lenguajes.

## Entorno instalado para esta ejecución

- CPU: AMD Ryzen 5 5600GT with Radeon Graphics.
- Sistema operativo: Windows 11 Pro, 64 bits.
- Memoria física detectada: aproximadamente 15,4 GiB.
- Python: 3.14.
- R: 4.6.2.
- Rust: 1.100.1, target `x86_64-pc-windows-gnu`.
- MinGW-w64/GCC: 16.2.0, runtime UCRT.

Los toolchains instalados localmente están en `TEMA 2/tools/` y se excluyen del control de versiones; no forman parte del código fuente entregable. En otro equipo se deben instalar los toolchains correspondientes y configurar `Rscript`, `cargo` y el enlazador GNU en `PATH`.

## Estado de Mojo

La documentación oficial de Mojo ofrece instalación para Linux y macOS, no para Windows nativo. Este equipo no tiene WSL configurado. No se incluyó una implementación ni se inventó un resultado de Mojo; para completar la comparación de cuatro lenguajes se requiere un entorno Linux/WSL autorizado y una ejecución medida allí.
