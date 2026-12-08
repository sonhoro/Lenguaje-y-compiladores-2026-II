# Benchmark de procesamiento intensivo

Este directorio implementa la **criba de Eratóstenes** en Python, R, Rust y Mojo. Los cuatro programas reciben el mismo límite `N` y cuentan los números primos entre 2 y `N`, inclusive. Se usa el mismo algoritmo iterativo en las cuatro implementaciones para hacer comparables la carga y el resultado.

## Requisitos

- Linux o WSL 2 para medir los cuatro lenguajes (Mojo no existe para Windows nativo; en Windows el ejecutor mide solo Python, R y Rust).
- Python 3.10 o posterior, R (`Rscript`), Rust (`cargo`) y Mojo (`mojo` en `PATH`). No se requieren paquetes de Python ni crates externos.

Preparación usada en Ubuntu 24.04 (como root):

```bash
apt-get install -y r-base-core rustup build-essential python3-venv
rustup default stable
python3 -m venv /opt/mojo && /opt/mojo/bin/pip install mojo
```

## Ejecutar

Desde `TEMA 2` dentro de WSL. Se copia al sistema de archivos de Linux para no medir el acceso a `/mnt/c`:

```bash
mkdir -p ~/tema2/Codigo && cp -r Codigo/Benchmark ~/tema2/Codigo/
PATH=/opt/mojo/bin:$PATH python3 ~/tema2/Codigo/Benchmark/run_benchmark.py --limit 10000000 --runs 5 --warmups 1 --output "$PWD/Informe/benchmark_results.csv"
```

`--limit` establece `N` (entre 2 y 10 000 000); `--runs` es el número de mediciones por lenguaje y `--warmups` las ejecuciones de calentamiento descartadas. El ejecutor compila Rust y Mojo una vez, verifica cada salida y rota el orden de los lenguajes. La duración incluye el inicio del proceso y el algoritmo, no la compilación. La memoria es el pico `VmHWM` en Linux (contador de pico en Windows).

## Algoritmo y validación

Cada implementación inicializa una marca por entero, descarta 0 y 1, y para cada primo `p` marca sus múltiplos a partir de `p²`. Luego cuenta las marcas que permanecen. Para los límites más comunes se valida además contra valores conocidos de la función contadora de primos:

| `N` | Primos hasta `N` |
|---:|---:|
| 1 000 000 | 78 498 |
| 5 000 000 | 348 513 |
| 10 000 000 | 664 579 |

Las representaciones de memoria no son idénticas entre lenguajes y el tiempo incluye el costo de iniciar cada intérprete o ejecutable. Por ello, las cifras describen estas implementaciones y este equipo; no deben interpretarse como una clasificación universal de los lenguajes.

## Entorno de la ejecución registrada

- CPU: AMD Ryzen 5 7520U with Radeon Graphics, 8 procesadores lógicos; 7,38 GiB asignados a WSL 2.
- Ubuntu 24.04 en WSL 2 sobre Windows 11 Pro.
- Python 3.12.3, R 4.3.3, rustc 1.100.1, Mojo 1.2.0.
