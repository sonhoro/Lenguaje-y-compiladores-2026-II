import argparse
import csv
import ctypes
import os
import platform
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
KNOWN_COUNTS = {
    1_000_000: 78_498,
    5_000_000: 348_513,
    10_000_000: 664_579,
}


class ProcessMemoryProbe:
    def __init__(self, process_id: int) -> None:
        self.platform = sys.platform
        self.peak_bytes = 0
        self.handle = None

        if self.platform == "win32":
            self._open_windows_process(process_id)
        elif self.platform.startswith("linux"):
            self.status_path = Path(f"/proc/{process_id}/status")
        else:
            raise RuntimeError(
                f"No hay medición de memoria pico implementada para {self.platform}."
            )

    def _open_windows_process(self, process_id: int) -> None:
        class MemoryCounters(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
                ("PrivateUsage", ctypes.c_size_t),
            ]

        self.counters_type = MemoryCounters
        self.kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.psapi = ctypes.WinDLL("psapi", use_last_error=True)
        self.kernel32.OpenProcess.argtypes = [
            ctypes.c_ulong,
            ctypes.c_bool,
            ctypes.c_ulong,
        ]
        self.kernel32.OpenProcess.restype = ctypes.c_void_p
        self.kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
        self.psapi.GetProcessMemoryInfo.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(MemoryCounters),
            ctypes.c_ulong,
        ]
        self.psapi.GetProcessMemoryInfo.restype = ctypes.c_bool

        process_query_information = 0x0400
        process_vm_read = 0x0010
        self.handle = self.kernel32.OpenProcess(
            process_query_information | process_vm_read, False, process_id
        )
        if not self.handle:
            raise ctypes.WinError(ctypes.get_last_error())

    def sample(self) -> int:
        if self.platform == "win32":
            counters = self.counters_type()
            counters.cb = ctypes.sizeof(counters)
            ok = self.psapi.GetProcessMemoryInfo(
                self.handle, ctypes.byref(counters), counters.cb
            )
            if not ok:
                raise ctypes.WinError(ctypes.get_last_error())
            self.peak_bytes = max(self.peak_bytes, counters.PeakWorkingSetSize)
        else:
            try:
                for line in self.status_path.read_text(encoding="ascii").splitlines():
                    if line.startswith("VmHWM:"):
                        self.peak_bytes = max(
                            self.peak_bytes, int(line.split()[1]) * 1024
                        )
                        break
            except FileNotFoundError:
                pass
        return self.peak_bytes

    def close(self) -> None:
        if self.handle:
            self.kernel32.CloseHandle(self.handle)
            self.handle = None


def _temporary_drive(root: Path) -> tuple[str, Path] | None:
    if os.name != "nt":
        return None

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    drives = kernel32.GetLogicalDrives()
    if not drives:
        raise ctypes.WinError(ctypes.get_last_error())

    for letter in "TSRQPNMLKJIHGFED":
        bit = 1 << (ord(letter) - ord("A"))
        if drives & bit:
            continue
        drive = f"{letter}:"
        subprocess.run(["subst", drive, str(root)], check=True)
        return drive, Path(f"{drive}\\")

    raise RuntimeError("No hay una letra de unidad libre para la ruta temporal.")


def _command_version(command: list[str], env: dict[str, str]) -> str:
    completed = subprocess.run(
        command, check=True, capture_output=True, text=True, env=env
    )
    return (completed.stdout or completed.stderr).strip().splitlines()[0]


def _hardware_details() -> dict[str, str]:
    details = {
        "cpu": platform.processor() or platform.machine(),
        "logical_cores": str(os.cpu_count() or "unknown"),
        "ram_gib": "unknown",
        "os": platform.platform(),
    }
    if os.name == "nt":
        powershell = shutil.which("powershell.exe") or shutil.which("powershell")
        if powershell:
            cpu = subprocess.run(
                [
                    powershell,
                    "-NoLogo",
                    "-NoProfile",
                    "-Command",
                    "(Get-CimInstance Win32_Processor | Select-Object -First 1 -ExpandProperty Name)",
                ],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
            ram_bytes = subprocess.run(
                [
                    powershell,
                    "-NoLogo",
                    "-NoProfile",
                    "-Command",
                    "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory",
                ],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
            if cpu:
                details["cpu"] = cpu
            if ram_bytes.isdigit():
                details["ram_gib"] = f"{int(ram_bytes) / (1024 ** 3):.2f}"
    elif sys.platform.startswith("linux") and hasattr(os, "sysconf"):
        page_size = os.sysconf("SC_PAGE_SIZE")
        pages = os.sysconf("SC_PHYS_PAGES")
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                details["cpu"] = line.partition(":")[2].strip()
                break
        details["ram_gib"] = f"{page_size * pages / (1024 ** 3):.2f}"
    return details


def _run_process(
    command: list[str], env: dict[str, str], cwd: Path
) -> tuple[float, float, str]:
    started = time.perf_counter()
    process = subprocess.Popen(
        command,
        cwd=str(cwd),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    probe = ProcessMemoryProbe(process.pid)
    try:
        probe.sample()
        while process.poll() is None:
            probe.sample()
            time.sleep(0.005)
        stdout, stderr = process.communicate()
    finally:
        probe.close()

    elapsed_ms = (time.perf_counter() - started) * 1000
    if process.returncode != 0:
        raise RuntimeError(
            f"Falló {command[0]} (código {process.returncode}):\n{stderr.strip()}"
        )

    result_lines = [
        line.partition("=")[2].strip()
        for line in stdout.splitlines()
        if line.startswith("RESULT=")
    ]
    if len(result_lines) != 1 or not result_lines[0].isdigit():
        raise RuntimeError(
            f"Salida de resultado inválida de {command[0]}: {stdout.strip()!r}"
        )
    return elapsed_ms, probe.peak_bytes / (1024 * 1024), result_lines[0]


def _prepare_environment(root: Path) -> dict[str, str]:
    env = os.environ.copy()
    tool_root = root / "tools"
    if not tool_root.is_dir():
        return env

    cargo_home = tool_root / "cargo"
    mingw_bin = tool_root / "mingw" / "mingw64" / "bin"
    rscript = tool_root / "R" / "R-4.6.2" / "bin" / "Rscript.exe"

    if os.name == "nt":
        if cargo_home.is_dir():
            env["CARGO_HOME"] = str(root / "tools" / "cargo")
            env["RUSTUP_HOME"] = str(root / "tools" / "rustup")
            env["PATH"] = str(cargo_home / "bin") + os.pathsep + env["PATH"]
        if mingw_bin.is_dir():
            env["PATH"] = str(mingw_bin) + os.pathsep + env["PATH"]
            env["GCC_EXEC_PREFIX"] = (
                str(root / "tools" / "mingw" / "mingw64" / "lib" / "gcc") + "\\"
            )
        if rscript.is_file():
            env["TEMA2_RSCRIPT"] = str(rscript)
    return env


def _resolve_commands(
    mapped_root: Path, env: dict[str, str]
) -> dict[str, list[str]]:
    python_script = mapped_root / "Codigo" / "Benchmark" / "Python" / "criba.py"
    r_script = mapped_root / "Codigo" / "Benchmark" / "R" / "criba.R"
    rust_project = mapped_root / "Codigo" / "Benchmark" / "Rust"
    rust_source = rust_project / "Cargo.toml"

    rscript = env.get("TEMA2_RSCRIPT") or shutil.which("Rscript")
    cargo = shutil.which("cargo", path=env.get("PATH"))
    if os.name == "nt":
        local_cargo = mapped_root / "tools" / "cargo" / "bin" / "cargo.exe"
        if local_cargo.is_file():
            cargo = str(local_cargo)
    if not rscript:
        raise RuntimeError("No se encontró Rscript; revisa la instalación de R.")
    env["TEMA2_RSCRIPT"] = str(rscript)
    if not cargo:
        raise RuntimeError("No se encontró Cargo; revisa la instalación de Rust.")

    rustc = shutil.which("rustc", path=env.get("PATH"))
    if os.name == "nt":
        local_rustc = mapped_root / "tools" / "cargo" / "bin" / "rustc.exe"
        if local_rustc.is_file():
            rustc = str(local_rustc)
    if not rustc:
        raise RuntimeError("No se encontró rustc.")

    host_info = subprocess.run(
        [rustc, "-vV"], check=True, capture_output=True, text=True, env=env
    ).stdout
    target = next(
        (line.partition(":")[2].strip() for line in host_info.splitlines() if line.startswith("host:")),
        None,
    )
    if not target:
        raise RuntimeError("No se pudo determinar el target anfitrión de Rust.")

    r_command = [rscript, "--vanilla", str(r_script)]
    if os.name == "nt":
        rscript_dir = Path(rscript).parent
        rterm = next(
            (
                candidate
                for candidate in (
                    rscript_dir / "Rterm.exe",
                    rscript_dir / "x64" / "Rterm.exe",
                )
                if candidate.is_file()
            ),
            None,
        )
        if rterm is None:
            raise RuntimeError(
                "No se encontró Rterm.exe junto a Rscript; no se puede medir "
                "la memoria del proceso de R con precisión."
            )
        r_command = [
            str(rterm),
            "--slave",
            "--vanilla",
            "-f",
            str(r_script),
            "--args",
        ]

    build = subprocess.run(
        [cargo, "build", "--release", "--target", target, "--manifest-path", str(rust_source)],
        cwd=str(rust_project),
        env=env,
        capture_output=True,
        text=True,
    )
    if build.returncode != 0:
        raise RuntimeError(
            "No se pudo compilar el benchmark Rust:\n"
            + build.stdout
            + build.stderr
        )

    executable = rust_project / "target" / target / "release"
    if os.name == "nt":
        executable = executable / "sieve_benchmark.exe"
    else:
        executable = executable / "sieve_benchmark"

    python = [
        sys.executable,
        str(python_script),
    ]
    commands = {
        "Python": python,
        "R": r_command,
        "Rust": [str(executable)],
    }

    # Mojo no existe en Windows nativo: solo se mide donde esté en PATH (Linux/WSL).
    mojo = shutil.which("mojo", path=env.get("PATH"))
    if mojo:
        binary = rust_project / "target" / "criba_mojo"
        source = mapped_root / "Codigo" / "Benchmark" / "Mojo" / "criba.mojo"
        subprocess.run([mojo, "build", str(source), "-o", str(binary)], env=env, check=True)
        commands["Mojo"] = [str(binary)]
    return commands


def _run_one(
    language: str,
    base_command: list[str],
    limit: int,
    env: dict[str, str],
    cwd: Path,
) -> tuple[float, float, int]:
    elapsed_ms, memory_mb, result_text = _run_process(
        base_command + [str(limit)], env, cwd
    )
    return elapsed_ms, memory_mb, int(result_text)


def _expected_count(limit: int) -> int | None:
    if limit in KNOWN_COUNTS:
        return KNOWN_COUNTS[limit]
    return None


def _write_results(
    path: Path,
    rows: list[dict[str, str | int | float]],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    columns = [
        "language",
        "runtime_version",
        "N",
        "prime_count",
        "runs",
        "mean_time_ms",
        "stdev_time_ms",
        "peak_memory_mb",
        "cpu",
        "logical_cores",
        "ram_gib",
        "os",
    ]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Benchmark de la criba de Eratóstenes en Python, R, Rust y Mojo."
    )
    parser.add_argument("--limit", type=int, default=1_000_000)
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--warmups", type=int, default=1)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "Informe" / "benchmark_results.csv",
    )
    args = parser.parse_args()
    if args.limit < 2 or args.limit > 10_000_000:
        parser.error("--limit debe estar entre 2 y 10 000 000.")
    if args.runs < 2:
        parser.error("--runs debe ser al menos 2.")
    if args.warmups < 0:
        parser.error("--warmups no puede ser negativo.")

    mapped = _temporary_drive(ROOT)
    mapped_root = mapped[1] if mapped else ROOT
    mount = mapped[0] if mapped else None
    try:
        env = _prepare_environment(mapped_root)
        commands = _resolve_commands(mapped_root, env)
        rustc = (
            mapped_root / "tools" / "cargo" / "bin" / "rustc.exe"
            if os.name == "nt"
            and (mapped_root / "tools" / "cargo" / "bin" / "rustc.exe").is_file()
            else Path(shutil.which("rustc", path=env.get("PATH")) or "rustc")
        )
        versions = {
            "Python": _command_version([sys.executable, "--version"], env),
            "R": _command_version([env["TEMA2_RSCRIPT"], "--version"], env),
            "Rust": _command_version([str(rustc), "--version"], env),
        }
        if "Mojo" in commands:
            versions["Mojo"] = _command_version(["mojo", "--version"], env)
        expected = _expected_count(args.limit)
        results: dict[str, list[float]] = {name: [] for name in commands}
        peak_memory: dict[str, float] = {name: 0.0 for name in commands}
        observed_counts: dict[str, int] = {}
        cwd = mapped_root / "Codigo" / "Benchmark"

        for iteration in range(args.warmups):
            for language, command in commands.items():
                elapsed, _, count = _run_one(
                    language, command, args.limit, env, cwd
                )
                if expected is not None and count != expected:
                    raise RuntimeError(
                        f"{language} devolvió {count}; se esperaba {expected}."
                    )
                print(
                    f"Calentamiento {iteration + 1}/{args.warmups}: "
                    f"{language} {elapsed:.1f} ms, resultado {count}"
                )

        languages = list(commands)
        for iteration in range(args.runs):
            offset = iteration % len(languages)
            order = languages[offset:] + languages[:offset]
            for language in order:
                elapsed, memory_mb, count = _run_one(
                    language, commands[language], args.limit, env, cwd
                )
                if expected is not None and count != expected:
                    raise RuntimeError(
                        f"{language} devolvió {count}; se esperaba {expected}."
                    )
                if language in observed_counts and observed_counts[language] != count:
                    raise RuntimeError(
                        f"Resultado inconsistente en {language}: {count}."
                    )
                observed_counts[language] = count
                results[language].append(elapsed)
                peak_memory[language] = max(peak_memory[language], memory_mb)
                print(
                    f"Medición {iteration + 1}/{args.runs}: "
                    f"{language} {elapsed:.1f} ms; pico {memory_mb:.2f} MB"
                )

        hardware = _hardware_details()
        rows: list[dict[str, str | int | float]] = []
        print("\nResumen")
        print("Lenguaje | Versión | Media (ms) | Desv. estándar (ms) | Pico (MB)")
        for language in languages:
            values = results[language]
            mean_ms = statistics.mean(values)
            stdev_ms = statistics.stdev(values)
            print(
                f"{language} | {versions[language]} | {mean_ms:.2f} | "
                f"{stdev_ms:.2f} | {peak_memory[language]:.2f}"
            )
            rows.append(
                {
                    "language": language,
                    "runtime_version": versions[language],
                    "N": args.limit,
                    "prime_count": observed_counts[language],
                    "runs": args.runs,
                    "mean_time_ms": round(mean_ms, 3),
                    "stdev_time_ms": round(stdev_ms, 3),
                    "peak_memory_mb": round(peak_memory[language], 3),
                    **hardware,
                }
            )

        output = args.output if args.output.is_absolute() else ROOT / args.output
        _write_results(output, rows)
        print(f"\nHardware: {hardware['cpu']}; {hardware['ram_gib']} GiB RAM; {hardware['os']}")
        print(f"CSV guardado en: {output}")
    finally:
        if mount:
            subprocess.run(["subst", mount, "/D"], check=True)


if __name__ == "__main__":
    main()
