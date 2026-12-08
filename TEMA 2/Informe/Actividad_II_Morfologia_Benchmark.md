# Actividad II. Análisis morfológico, sintáctico y benchmarking

## 1. Alcance y criterio

El apartado 3.2 de la guía selecciona explícitamente R, Python, Rust y Mojo. La estructura general del informe, en cambio, menciona Zig, Rust, Python y JavaScript; también cambia el dominio de drones por microredes en una línea. Para resolver la contradicción se sigue el apartado específico de la Actividad II y el enunciado específico de la Actividad III: R, Python, Rust y Mojo; DSL para drones. Esta decisión debe confirmarse con la cátedra antes de la entrega.

El análisis léxico describe cómo se convierten caracteres en tokens; el análisis sintáctico explica cómo esos tokens se agrupan según una gramática. La tokenización de un lenguaje formal se rige por reglas deterministas del lenguaje y no equivale a la segmentación probabilística de texto usada por un modelo de lenguaje.

## 2. Entornos y mecanismo de ejecución

| Lenguaje | Enfoque y ejecución | Construcción analizada |
|---|---|---|
| R | Lenguaje dinámico para estadística y gráficos. La implementación de referencia evalúa expresiones en un entorno de ejecución; sus operaciones vectorizadas pueden evitar bucles interpretados, pero no toda operación en R es vectorizada. | [criba.R](../Codigo/Benchmark/R/criba.R) |
| Python | Lenguaje dinámico de propósito general. CPython compila el fuente a bytecode y lo ejecuta en su máquina virtual. El GIL caracteriza la configuración convencional de CPython, pero esta prueba es monohilo y no mide concurrencia. | [criba.py](../Codigo/Benchmark/Python/criba.py) |
| Rust | Lenguaje de sistemas con tipos estáticos, propiedad y préstamos. Cargo compila la versión `release` a un ejecutable nativo para el target GNU de Linux; la prueba no incluye el tiempo de compilación. | [main.rs](../Codigo/Benchmark/Rust/src/main.rs) y [Cargo.toml](../Codigo/Benchmark/Rust/Cargo.toml) |
| Mojo | Lenguaje de sistemas con sintaxis familiar a Python y compilación basada en MLIR/LLVM (Modular, s. f.-a). Se compila con `mojo build` a un ejecutable nativo en Linux (WSL 2); la prueba no incluye el tiempo de compilación. | [criba.mojo](../Codigo/Benchmark/Mojo/criba.mojo) |

## 3. Análisis morfológico y léxico

### 3.1 R

- **Identificadores:** distinguen mayúsculas de minúsculas. Normalmente comienzan por una letra o por un punto que no vaya seguido de un dígito; después pueden contener letras, dígitos, puntos y guiones bajos. Los nombres no sintácticos pueden escribirse entre acentos graves.
- **Palabras reservadas:** `if`, `else`, `repeat`, `while`, `function`, `for`, `in`, `next`, `break`, `TRUE`, `FALSE`, `NULL`, `Inf`, `NaN`, `NA`, `NA_integer_`, `NA_real_`, `NA_complex_` y `NA_character_`.
- **Literales:** numéricos decimales y hexadecimales, enteros con sufijo `L`, complejos con sufijo `i`, cadenas entre comillas simples o dobles, valores lógicos y valores especiales como `NULL` y `NA`.
- **Separadores y operadores:** paréntesis, corchetes, llaves, coma y punto y coma; operadores aritméticos, relacionales, lógicos y de asignación como `<-`, `->` y `=`.
- **Elementos ignorados o estructurales:** `#` inicia un comentario de línea. Los espacios separan tokens; las llaves delimitan bloques. El salto de línea suele separar expresiones, aunque puede continuar una expresión incompleta.

La referencia de R describe sus tokens, expresiones, palabras reservadas y estructuras de control (R Core Team, 2026).

### 3.2 Python

- **Identificadores:** comienzan con `_` o un carácter Unicode válido para inicio de identificador y continúan con caracteres Unicode válidos, dígitos o `_`. Son sensibles a mayúsculas y minúsculas; Python normaliza los identificadores según NFKC.
- **Palabras clave estrictas:** `False`, `None`, `True`, `and`, `as`, `assert`, `async`, `await`, `break`, `class`, `continue`, `def`, `del`, `elif`, `else`, `except`, `finally`, `for`, `from`, `global`, `if`, `import`, `in`, `is`, `lambda`, `nonlocal`, `not`, `or`, `pass`, `raise`, `return`, `try`, `while`, `with` y `yield`. `match`, `case`, `_` y `type` son palabras clave suaves, cuyo significado depende del contexto.
- **Literales:** enteros decimales, binarios, octales y hexadecimales; flotantes con punto o exponente; complejos con `j`; cadenas con comillas simples, dobles o triples, prefijos de formato y secuencias de escape; `True`, `False` y `None`.
- **Separadores y operadores:** `()`, `[]`, `{}`, comas, dos puntos, punto y coma, punto, asignación, operadores aritméticos, relacionales, lógicos y de pertenencia.
- **Elementos ignorados o estructurales:** `#` inicia un comentario de línea. La sangría significativa genera tokens `INDENT` y `DEDENT`; los bloques no requieren llaves, sino una cabecera terminada en `:` y un cuerpo indentado. Los espacios separan tokens y los saltos de línea delimitan instrucciones lógicas.

La referencia oficial especifica la generación de tokens, la sangría y la gramática de sentencias compuestas de Python (Python Software Foundation, s. f.-a, s. f.-b).

### 3.3 Rust

- **Identificadores:** siguen las clases Unicode XID, con `_` permitido al inicio. Son sensibles a mayúsculas y minúsculas. Los identificadores crudos `r#nombre` permiten usar algunos nombres reservados en posiciones de identificador.
- **Palabras clave:** la referencia distingue estrictas, reservadas y débiles. Estrictas: `as`, `async`, `await`, `break`, `const`, `continue`, `crate`, `dyn`, `else`, `enum`, `extern`, `false`, `fn`, `for`, `if`, `impl`, `in`, `let`, `loop`, `match`, `mod`, `move`, `mut`, `pub`, `ref`, `return`, `self`, `Self`, `static`, `struct`, `super`, `trait`, `true`, `type`, `unsafe`, `use`, `where` y `while`. Reservadas: `abstract`, `become`, `box`, `do`, `final`, `gen`, `macro`, `override`, `priv`, `try`, `typeof`, `unsized`, `virtual` y `yield`. Débiles: `'static`, `macro_rules`, `raw`, `safe` y `union`; su disponibilidad puede depender de la edición.
- **Literales:** enteros en varias bases y con sufijos de tipo, flotantes, booleanos, caracteres, cadenas, cadenas crudas, literales de byte y cadenas C.
- **Separadores y operadores:** paréntesis, corchetes y llaves; comas y punto y coma; operadores aritméticos, de comparación, lógicos, de referencia y de asignación.
- **Elementos ignorados o estructurales:** `//` inicia comentarios de línea y `/* ... */` comentarios de bloque anidables; existen comentarios de documentación. Las llaves delimitan bloques. Una expresión final puede omitir el punto y coma y convertirse en el valor del bloque.

La referencia de Rust distingue las clases de palabras clave y documenta tokens y expresiones de bucle (The Rust Project Developers, s. f.-a, s. f.-b, s. f.-c).

### 3.4 Mojo

- **Identificadores:** los identificadores regulares comienzan por letra ASCII o `_` y continúan con letras ASCII, dígitos o `_`; distinguen mayúsculas y minúsculas. Los acentos graves permiten identificadores escapados.
- **Palabras clave:** control (`if`, `elif`, `else`, `for`, `while`, `break`, `continue`, `pass`, `return`, `match`, `case`, `with`); errores (`try`, `except`, `finally`, `raise`, `assert`); declaraciones (`def`, `lambda`, `struct`, `trait`, `var`, `ref`); operadores-palabra (`and`, `or`, `not`, `in`, `is`); importación (`import`, `from`, `as`); compilación (`comptime`); declaraciones con restricciones (`raises`, `where`); valores (`True`, `False`, `None`, `Self`); reservadas aún sin uso (`class`, `del`, `fn`, `global`, `nonlocal`, `yield`). `mut`, `out`, `deinit` e `imm` son convenciones de argumentos, no palabras reservadas.
- **Literales:** enteros, flotantes, cadenas, cadenas de plantilla, booleanos, `None` y `Self`.
- **Separadores y operadores:** paréntesis, corchetes, llaves, coma, punto y coma, dos puntos, punto, flecha de tipo de retorno y operadores simbólicos.
- **Elementos ignorados o estructurales:** `#` inicia comentarios de línea. La sangría delimita bloques; las cabeceras compuestas terminan con `:`. Los puntos y coma pueden separar instrucciones simples en una línea, pero no son obligatorios al final.

La referencia de Mojo 1.2.0 especifica identificadores, palabras clave, literales, delimitadores y reglas de sangría (Modular, s. f.-b, s. f.-d).

Los inventarios de palabras clave de Rust y Mojo tienen categorías y reglas contextuales, por lo que la lista debe leerse junto con las referencias oficiales citadas al final. Las versiones documentales consultadas no son idénticas a una especificación congelada del compilador; el entorno del benchmark se registra por separado.

## 4. Estructuras sintácticas observadas

Las siguientes reglas son esquemas simplificados de las estructuras relevantes, no gramáticas completas de cada lenguaje. `suite` representa el cuerpo que acepta cada construcción.

### Python

```ebnf
if_stmt     ::= "if" expression ":" suite
                ("elif" expression ":" suite)*
                ["else" ":" suite]
while_stmt  ::= "while" expression ":" suite ["else" ":" suite]
for_stmt    ::= "for" target "in" expression ":" suite ["else" ":" suite]
funcdef     ::= ["async"] "def" NAME parameters [ "->" expression ] ":" suite
suite       ::= simple_stmt+
              | NEWLINE INDENT statement+ DEDENT
```

El analizador léxico produce `INDENT` y `DEDENT`; así, el análisis sintáctico puede reconocer la jerarquía del cuerpo sin llaves.

### R

```ebnf
if_expr     ::= "if" "(" expr ")" expr ["else" expr]
while_expr  ::= "while" "(" expr ")" expr
for_expr    ::= "for" "(" SYMBOL "in" expr ")" expr
function    ::= "function" "(" formals ")" expr
block       ::= "{" [expr (";" | NEWLINE)?]* "}"
```

R permite que una expresión de control devuelva el valor de la rama ejecutada. Los paréntesis alrededor de la condición y las llaves del bloque hacen explícita la agrupación; una sola expresión puede ocupar el cuerpo sin llaves.

### Rust

```ebnf
function    ::= "fn" IDENT "(" [parameters] ")" ["->" type] block
if_expr     ::= "if" condition block ["else" (block | if_expr)]
while_expr  ::= "while" condition block
for_expr    ::= "for" pattern "in" expression block
block       ::= "{" statement* [expression] "}"
```

En Rust, `if` y los bucles son expresiones. El cuerpo usa llaves; las instrucciones suelen terminar en `;`, mientras que una expresión final sin `;` puede determinar el valor del bloque. En la criba, el recorrido de candidatos se expresa con `while` y el conteo final con `for`.

### Mojo

```ebnf
function    ::= "def" IDENT "(" [parameters] ")" [ "->" type ] ":" suite
if_stmt     ::= "if" expression ":" suite
                ("elif" expression ":" suite)*
                ["else" ":" suite]
while_stmt  ::= "while" expression ":" suite
for_stmt    ::= "for" target "in" expression ":" suite
suite       ::= NEWLINE INDENT statement+ DEDENT
```

El esquema destaca la sintaxis de bloques indentados y las cabeceras con `:` que comparte con Python, sin implicar equivalencia semántica (Modular, s. f.-c). En particular, Mojo ofrece convenciones de propiedad y control estático que no se deducen solo de la forma superficial del código.

## 5. Benchmarking reproducible

Se ejecutó la misma criba iterativa de Eratóstenes para contar primos `p` con `2 ≤ p ≤ N`, con `N = 10 000 000`. El ejecutor realizó una compilación Rust `release` y una de Mojo, una ejecución de calentamiento descartada y cinco mediciones por lenguaje; comprobó el resultado conocido `π(10 000 000) = 664 579` en cada corrida y rotó el orden de los lenguajes en las repeticiones.

| Lenguaje | Versión del entorno | Ejecución | N | Primos | Mediciones | Media (ms) | Desv. estándar (ms) | Pico de memoria (MB) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Python | CPython 3.12.3 | Bytecode / VM | 10 000 000 | 664 579 | 5 | 1 439,33 | 31,82 | 19,16 |
| R | R 4.3.3 | `Rscript` | 10 000 000 | 664 579 | 5 | 2 761,63 | 47,86 | 100,96 |
| Rust | rustc 1.100.1, `x86_64-unknown-linux-gnu` | Binario nativo `release` | 10 000 000 | 664 579 | 5 | 87,35 | 6,87 | 11,38 |
| Mojo | Mojo 1.2.0 | Binario nativo (`mojo build`) | 10 000 000 | 664 579 | 5 | 201,97 | 14,74 | 19,42 |

**Equipo:** AMD Ryzen 5 7520U with Radeon Graphics, 8 procesadores lógicos, 7,38 GiB de RAM asignada a WSL 2 y Ubuntu 24.04 sobre Windows 11 Pro. Las cuatro mediciones se hicieron en este mismo entorno. Las cifras detalladas también están en [benchmark_results.csv](benchmark_results.csv).

En Linux se mide el pico de memoria residente (`VmHWM`) del proceso que ejecuta el algoritmo. Los fuentes y binarios se copian al sistema de archivos de Linux para no medir el acceso a `/mnt/c`. La configuración de ejecución, compilación, muestreo y validación está en [README.md](../Codigo/Benchmark/README.md).

El orden de tiempos en este equipo fue Rust, Mojo, Python y R. No es una clasificación universal: Rust y Mojo se compilaron con optimizaciones, y las implementaciones usan representaciones de datos distintas. El tiempo incluye iniciar el intérprete o ejecutable, pero excluye compilar Rust y Mojo. La medición es monohilo y no permite concluir rendimiento relativo en tareas vectorizadas, paralelas, de E/S o de GPU. Las cifras corresponden a WSL 2 y no a un Linux instalado directamente en el equipo.

## 6. Fuentes

Modular. (s. f.-a). *Mojo compiler walkthrough*. https://github.com/modular/modular/blob/main/Mojo/docs/compiler/MojoCompilerWalkthrough.md

Modular. (s. f.-b). *Mojo identifiers, keywords, and conventions reference*. https://mojolang.org/docs/reference/keywords/

Modular. (s. f.-c). *Mojo language reference*. https://mojolang.org/docs/reference/

Modular. (s. f.-d). *Mojo lexical structure reference*. https://mojolang.org/docs/reference/lexical-structure/

Python Software Foundation. (s. f.-a). *Compound statements*. Python 3.14 language reference. https://docs.python.org/3/reference/compound_stmts.html

Python Software Foundation. (s. f.-b). *Lexical analysis*. Python 3.14 language reference. https://docs.python.org/3/reference/lexical_analysis.html

R Core Team. (2026). *R language definition* (R 4.6.2). https://cran.r-project.org/doc/manuals/r-release/R-lang.html

The Rust Project Developers. (s. f.-a). *Keywords*. The Rust Reference. https://doc.rust-lang.org/reference/keywords.html

The Rust Project Developers. (s. f.-b). *Loops and other breakable expressions*. The Rust Reference. https://doc.rust-lang.org/reference/expressions/loop-expr.html

The Rust Project Developers. (s. f.-c). *Tokens*. The Rust Reference. https://doc.rust-lang.org/reference/tokens.html
