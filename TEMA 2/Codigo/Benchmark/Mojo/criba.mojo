from std.sys import argv


def contar_primos(limite: Int) -> Int:
    if limite < 2:
        return 0

    var es_primo = List[UInt8](length=limite + 1, fill=1)
    es_primo[0] = 0
    es_primo[1] = 0

    var primo = 2
    while primo <= limite // primo:
        if es_primo[primo] != 0:
            var multiplo = primo * primo
            while multiplo <= limite:
                es_primo[multiplo] = 0
                multiplo += primo
        primo += 1

    var cantidad = 0
    for numero in range(2, limite + 1):
        if es_primo[numero] != 0:
            cantidad += 1
    return cantidad


def main() raises:
    var argumentos = argv()
    if len(argumentos) != 2:
        raise Error("Uso: criba <limite>")

    var limite = Int(String(argumentos[1]))
    if limite < 0:
        raise Error("El límite no puede ser negativo.")

    print("RESULT=", contar_primos(limite), sep="")
