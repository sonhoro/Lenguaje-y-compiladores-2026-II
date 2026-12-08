import sys
from math import isqrt


def contar_primos(limite: int) -> int:
    if limite < 2:
        return 0

    es_primo = bytearray(b"\x01") * (limite + 1)
    es_primo[0] = 0
    es_primo[1] = 0

    for primo in range(2, isqrt(limite) + 1):
        if es_primo[primo]:
            for multiplo in range(primo * primo, limite + 1, primo):
                es_primo[multiplo] = 0

    cantidad = 0
    for numero in range(2, limite + 1):
        if es_primo[numero]:
            cantidad += 1
    return cantidad


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Uso: criba.py <limite>")

    try:
        limite = int(sys.argv[1])
    except ValueError as error:
        raise SystemExit("El límite debe ser un entero.") from error

    if limite < 0:
        raise SystemExit("El límite no puede ser negativo.")

    print(f"RESULT={contar_primos(limite)}")


if __name__ == "__main__":
    main()
