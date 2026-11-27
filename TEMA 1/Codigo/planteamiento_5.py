r"""Planteamiento 5: límites de regex, retroceso y análisis PEG.

Ejecutar desde la raíz del repositorio:
    python "TEMA 1\Codigo\planteamiento_5.py"

Solo utiliza la biblioteca estándar de Python.
"""

import multiprocessing
import re
import time


# Este patrón reconoce un par exterior con cero o más pares interiores vacíos.
# Su profundidad máxima es dos: no pretende reconocer cualquier anidamiento.
REGEX_PROFUNDIDAD_2 = re.compile(r"\((?:\(\))*\)")


def demostrar_limites_regex():
    print("\n1. LÍMITE DEL RECONOCIMIENTO LÉXICO")
    print("Regex de profundidad máxima 2:", REGEX_PROFUNDIDAD_2.pattern)
    ejemplos = [
        ("()", True),
        ("(())", True),
        ("(()())", True),
        ("((()))", False),  # Está balanceada, pero tiene profundidad 3.
        ("(()", False),
        ("())", False),
    ]
    for texto, esperado in ejemplos:
        reconocido = REGEX_PROFUNDIDAD_2.fullmatch(texto) is not None
        assert reconocido == esperado, f"Resultado inesperado para {texto!r}"
        print(f"  {texto!r:10} -> {'aceptada' if reconocido else 'rechazada'}")

    print("  '((()))' es válida, pero queda fuera del límite elegido.")
    print("  Con estados finitos, dos profundidades distintas deben compartir")
    print("  un estado. Los mismos cierres balancearían una, pero no la otra.")
    print("  Algunas bibliotecas regex tienen extensiones que van más allá.")


def _medir_regex_con_retroceso(texto, conexion):
    """Se ejecuta en otro proceso para poder interrumpir una prueba lenta."""
    inicio = time.perf_counter()
    reconocido = re.fullmatch(r"(a+)+", texto) is not None
    conexion.send((reconocido, time.perf_counter() - inicio))
    conexion.close()


def medir_retroceso_con_limite(texto, limite_segundos=2.0):
    # El límite incluye el arranque del proceso, además del tiempo del patrón.
    receptor, emisor = multiprocessing.Pipe(duplex=False)
    proceso = multiprocessing.Process(
        target=_medir_regex_con_retroceso, args=(texto, emisor)
    )
    proceso.start()
    emisor.close()
    proceso.join(limite_segundos)
    if proceso.is_alive():
        proceso.terminate()
        proceso.join()
        receptor.close()
        return None
    if proceso.exitcode != 0 or not receptor.poll():
        receptor.close()
        raise RuntimeError("Falló el proceso que medía la expresión regular")
    resultado = receptor.recv()
    receptor.close()
    return resultado


def solo_letras_a(texto):
    """Reconoce el mismo lenguaje que (a+)+ mediante una pasada sin retroceso."""
    return bool(texto) and all(caracter == "a" for caracter in texto)


def demostrar_retroceso():
    print("\n2. RETROCESO FRENTE A UNA PASADA LINEAL")
    print("Patrón vulnerable: (a+)+; entrada: muchas 'a' seguidas de '!'")
    print("La prueba usa longitudes fijas y un límite de 2 s por proceso.")
    for texto in ("", "aaa", "aaa!"):
        regex = re.fullmatch(r"(a+)+", texto) is not None
        lineal = solo_letras_a(texto)
        assert regex == lineal
        print(f"  {texto!r:8} -> {'aceptada' if lineal else 'rechazada'} por ambos")
    for cantidad in (10, 14, 18, 22):
        texto = "a" * cantidad + "!"
        medicion = medir_retroceso_con_limite(texto)

        inicio = time.perf_counter()
        lineal = solo_letras_a(texto)
        tiempo_lineal = time.perf_counter() - inicio
        assert not lineal

        if medicion is None:
            tiempo_regex = "interrumpida por límite"
        else:
            reconocido, segundos = medicion
            assert not reconocido
            tiempo_regex = f"{segundos:.6f} s"
        print(
            f"  {cantidad:2} letras: regex = {tiempo_regex}; "
            f"pasada lineal = {tiempo_lineal:.6f} s"
        )
    print("  Los tiempos dependen del equipo; el contraste es conceptual.")
    print("  La pasada manual es afín al enfoque sin retroceso de RE2,")
    print("  pero no utiliza ni implementa el motor RE2.")


class ParserPEG:
    """Parser descendente para una PEG sin recursión izquierda.

    expresion <- termino ('+' termino)*
    termino   <- primario ('*' primario)*
    primario  <- numero / '(' expresion ')'
    numero    <- [0-9]+

    Se ignoran espacios entre componentes y se exige consumir toda la entrada.
    La elección '/' prueba primero numero; si falla, restaura la posición y
    prueba la alternativa entre paréntesis. '*' tiene prioridad sobre '+'.
    """

    def __init__(self, texto):
        self.texto = texto
        self.posicion = 0

    def _espacios(self):
        while self.posicion < len(self.texto) and self.texto[self.posicion].isspace():
            self.posicion += 1

    def _simbolo(self, simbolo):
        inicio = self.posicion
        self._espacios()
        if self.texto.startswith(simbolo, self.posicion):
            self.posicion += len(simbolo)
            return True
        self.posicion = inicio
        return False

    def _numero(self):
        inicio = self.posicion
        self._espacios()
        primer_digito = self.posicion
        while self.posicion < len(self.texto) and "0" <= self.texto[self.posicion] <= "9":
            self.posicion += 1
        if self.posicion == primer_digito:
            self.posicion = inicio
            return False
        return True

    def _primario(self):
        inicio = self.posicion
        if self._numero():  # Primera alternativa de la elección priorizada.
            return True
        self.posicion = inicio
        if self._simbolo("(") and self._expresion() and self._simbolo(")"):
            return True
        self.posicion = inicio
        return False

    def _termino(self):
        inicio = self.posicion
        if not self._primario():
            self.posicion = inicio
            return False
        while True:
            antes = self.posicion
            if not (self._simbolo("*") and self._primario()):
                self.posicion = antes
                return True

    def _expresion(self):
        inicio = self.posicion
        if not self._termino():
            self.posicion = inicio
            return False
        while True:
            antes = self.posicion
            if not (self._simbolo("+") and self._termino()):
                self.posicion = antes
                return True

    def reconocer(self):
        # Cada llamada comienza desde el principio y exige fin de entrada.
        self.posicion = 0
        if not self._expresion():
            return False
        self._espacios()
        return self.posicion == len(self.texto)


def demostrar_peg():
    print("\n3. GRAMÁTICA PEG PARA EXPRESIONES ANIDADAS")
    print("  expresion <- termino ('+' termino)*")
    print("  termino   <- primario ('*' primario)*")
    print("  primario  <- numero / '(' expresion ')'")
    print("  numero    <- [0-9]+")
    ejemplos = [
        ("42", True),
        ("2 + 3 * 4", True),
        ("(2 + 3) * 4", True),
        ("(((1 + 2)))", True),
        ("1 + (2 * (3 + 4))", True),
        ("", False),
        ("()", False),
        ("1 +", False),
        ("(1 + 2", False),
        ("1 + 2)", False),
        ("1 2", False),
        ("2 ** 3", False),
    ]
    for texto, esperado in ejemplos:
        reconocido = ParserPEG(texto).reconocer()
        assert reconocido == esperado, f"Resultado inesperado para {texto!r}"
        print(f"  {texto!r:25} -> {'válida' if reconocido else 'inválida'}")
    print("  La recursión permite anidar, sujeta al límite de recursión de Python.")


if __name__ == "__main__":
    # La protección es necesaria para crear procesos también en Windows.
    multiprocessing.freeze_support()
    demostrar_limites_regex()
    demostrar_retroceso()
    demostrar_peg()
