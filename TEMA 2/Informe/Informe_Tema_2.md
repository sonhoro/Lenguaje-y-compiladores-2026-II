# Tema 2. Los lenguajes de programación

**Universidad Nacional Experimental de Guayana**  
**Asignatura:** Lenguaje y compiladores 2026-II  
**Sección:** 01  
**Docente:** Félix Márquez  
**Integrantes:** completar antes de entregar  
**Fecha:** completar antes de entregar

## Resumen académico

Este informe estudia cómo los paradigmas, las reglas léxicas y la sintaxis influyen en la expresión y ejecución de programas. Compara los paradigmas imperativo, orientado a objetos, funcional, lógico y concurrente; analiza las estructuras morfológicas y sintácticas de R, Python, Rust y Mojo; y presenta un benchmark de la criba de Eratóstenes para R, Python, Rust y Mojo. Con N = 10 000 000, las medias observadas fueron 2 761,63 ms para R, 1 439,33 ms para Python, 201,97 ms para Mojo y 87,35 ms para Rust, con el mismo conteo validado de 664 579 primos. Las mediciones se hicieron en Ubuntu 24.04 sobre WSL 2. Finalmente, se especifica AERO, un DSL académico para describir misiones simuladas de drones, con reglas léxicas, gramática, contratos de seguridad y dos programas operativos. Las mediciones se limitan a este equipo y a estas implementaciones; no constituyen una clasificación universal.

## Introducción

Un lenguaje de programación articula convenciones léxicas que convierten caracteres en tokens, reglas sintácticas que organizan esos tokens y una semántica que determina su significado y ejecución. El estudio de estos niveles ayuda a explicar por qué dos programas que resuelven el mismo problema pueden diferir en legibilidad, control de recursos y costo de ejecución.

Este trabajo relaciona los paradigmas de programación con los mecanismos concretos de R, Python, Rust y Mojo; mide una carga común en un mismo entorno Linux (WSL 2); y aplica los conceptos de diseño de lenguajes en AERO, una propuesta de DSL para supervisión de misiones de drones dentro de un simulador. La guía contiene inconsistencias entre su sección específica de actividades y el esquema general del informe; se documenta la interpretación adoptada en la Actividad II.

## Desarrollo

## Actividad I. Matriz descriptiva y análisis de paradigmas

### 1. Criterio de análisis

Un paradigma de programación es una forma de organizar y expresar la solución de un problema: determina qué abstracciones ofrece el lenguaje y cómo se representan el estado, el control y la composición del programa. Los paradigmas no son categorías excluyentes de lenguajes. Un mismo lenguaje puede permitir varios estilos, aunque algunas de sus construcciones y convenciones hagan más natural uno que otro (Sebesta, 2016; Scott, 2015).

La comparación siguiente considera el modelo de cómputo, el papel del estado, el control del flujo, las abstracciones principales y los compromisos de cada enfoque. Los ejemplos son orientativos: no implican que un lenguaje solo admita el paradigma con el que se asocia habitualmente.

### 2. Matriz comparativa

| Paradigma | Modelo de cómputo y abstracción | Estado, control y efectos | Ventajas | Costos y riesgos | Ejemplos representativos |
|---|---|---|---|---|---|
| **Imperativo / estructural** | El programa describe una secuencia de instrucciones que transforma el estado. La programación estructurada organiza el flujo con secuencia, selección y repetición, en vez de depender de saltos arbitrarios. | El flujo lo determina explícitamente el programador. Las variables suelen poder cambiar y las operaciones pueden producir efectos observables, como modificar memoria, archivos o dispositivos. | Es directo para describir algoritmos paso a paso, controladores y operaciones cercanas al hardware. Facilita razonar sobre el orden de las acciones y, en muchos entornos, ofrece control detallado de recursos. | El estado mutable compartido y los efectos ocultos dificultan el razonamiento local, las pruebas y el paralelismo. Los errores pueden depender del orden de ejecución o de una actualización olvidada. | C, Fortran y los bloques imperativos presentes en Python, Rust y otros lenguajes multiparadigma. |
| **Orientado a objetos (POO)** | El sistema se modela como objetos que combinan datos y operaciones. La encapsulación protege invariantes; el polimorfismo permite usar una interfaz común con implementaciones distintas. | El estado normalmente pertenece a objetos y cambia mediante sus operaciones. El despacho dinámico decide qué implementación ejecutar según el tipo concreto. El flujo suele ser imperativo, aunque los objetos pueden colaborar mediante mensajes o llamadas. | Agrupa responsabilidades, permite sustituir implementaciones y modela dominios con entidades e invariantes. Las interfaces y el polimorfismo facilitan extender sistemas sin acoplar cada cliente a una clase concreta. | La herencia profunda puede acoplar subclases a detalles de implementación; el estado mutable y los efectos compartidos aumentan la complejidad. La POO no exige herencia: la composición suele permitir reutilizar comportamientos con menos acoplamiento. | Smalltalk, Java y C#; clases en Python; encapsulación y polimorfismo mediante estructuras, métodos y traits en Rust, que no tiene clases ni herencia clásica. |
| **Funcional** | El cómputo se expresa mediante evaluación y composición de funciones. Las funciones de primera clase pueden pasarse como datos, retornarse y almacenarse; las funciones de orden superior reciben o producen otras funciones. | Se favorece la inmutabilidad y la transparencia referencial: una expresión pura puede sustituirse por su valor sin cambiar el comportamiento. Esto reduce efectos colaterales y facilita pruebas y razonamiento. La evaluación perezosa es una estrategia disponible en algunos lenguajes, no una propiedad obligatoria de todo lenguaje funcional. | La ausencia de mutaciones inesperadas facilita la composición, las pruebas y la concurrencia. Las transformaciones sobre colecciones pueden expresarse declarativamente y reutilizarse. | Modelar entrada/salida y otros efectos requiere abstraerlos explícitamente o usar mecanismos del lenguaje. La evaluación perezosa puede complicar la estimación del consumo de memoria o del momento en que ocurre un cálculo; no siempre es más eficiente. | Haskell, Elm y Clojure; características funcionales en Rust, Python y JavaScript. |
| **Lógico / declarativo** | El programa expresa hechos y relaciones; una consulta pregunta si una relación se cumple o qué valores satisfacen una condición. En Prolog, la unificación intenta hacer compatibles términos y la resolución busca derivar una respuesta a partir de reglas, típicamente cláusulas de Horn. | El programador describe qué relaciones deben cumplirse y delega al motor gran parte de la búsqueda y el orden de evaluación. No desaparece todo control: el orden de las cláusulas, la búsqueda y el retroceso pueden afectar rendimiento y terminación. | Es expresivo para problemas de reglas, restricciones, relaciones y búsqueda combinatoria. La especificación puede aproximarse al dominio del problema y separar la relación buscada de los pasos de ejecución. | El orden de búsqueda puede producir costos impredecibles; una regla recursiva mal planteada puede no terminar. Para problemas muy operativos, el flujo implícito puede ser menos intuitivo que un algoritmo paso a paso. | Prolog y lenguajes de reglas o de restricciones. |
| **Concurrente / basado en actores** | La computación se divide en entidades concurrentes (actores o procesos) que reciben mensajes y realizan acciones de forma independiente. Un actor puede mantener estado privado y responder a mensajes, sin exponerlo como memoria compartida. | El aislamiento y el paso de mensajes reducen las carreras causadas por lecturas y escrituras concurrentes sobre el mismo estado. El orden entre mensajes de actores distintos y los fallos siguen requiriendo diseño explícito; el modelo no elimina todos los errores de concurrencia. | Favorece la escalabilidad, la distribución y la tolerancia a fallos. El aislamiento ayuda a evitar interferencias entre componentes y hace más explícitos los límites de comunicación. | La comunicación asíncrona introduce problemas de coordinación, supervisión, orden y recuperación. Los mensajes pueden llegar tarde, acumularse o no producir el resultado esperado si el protocolo está mal diseñado. | Erlang/OTP y sistemas que adoptan actores o procesos ligeros con comunicación por mensajes. |

### 3. Análisis por paradigma

#### 3.1 Imperativo y estructural

En el paradigma imperativo, resolver un problema significa especificar una transformación de estado mediante instrucciones ordenadas. Una asignación como `contador = contador + 1` modifica el estado; una condición y un bucle determinan qué instrucciones se ejecutan y cuántas veces. Por ello, el orden es parte esencial del significado del programa.

La programación estructurada refina este enfoque organizando el flujo con bloques, decisiones y ciclos. No elimina la mutabilidad ni los efectos secundarios, pero favorece una estructura de control más local y legible. Este estilo resulta natural cuando cada paso corresponde a una acción física o de sistema; por ejemplo, leer un sensor, validar su valor y emitir una orden al actuador.

La principal dificultad aparece cuando múltiples componentes modifican el mismo estado. El resultado depende entonces de quién escribe, cuándo lo hace y qué valores observa cada operación. La disciplina de modularizar y limitar el estado reduce el problema, pero no cambia la base imperativa del modelo.

#### 3.2 Orientado a objetos

La POO organiza el sistema alrededor de objetos que agrupan estado y comportamiento. La **encapsulación** controla el acceso al estado; la **abstracción** expone las operaciones relevantes sin exigir conocer su implementación; y el **polimorfismo** permite que objetos de tipos distintos respondan a una interfaz común.

Herencia y composición no son equivalentes. La herencia establece una relación entre tipos y puede permitir reutilizar o especializar comportamiento, pero también crea dependencias entre la clase base y sus subclases. La composición construye un objeto combinando otros objetos que cumplen responsabilidades acotadas; suele ser preferible cuando la relación es “tiene un” o cuando se quiere cambiar una estrategia sin alterar una jerarquía.

La POO es útil para sistemas con componentes que mantienen invariantes y ofrecen operaciones claras. No garantiza por sí sola buen diseño: clases demasiado grandes, jerarquías rígidas o estado compartido sin control pueden volver el sistema difícil de modificar.

#### 3.3 Funcional

En programación funcional, las funciones son valores que pueden componerse y reutilizarse. La **inmutabilidad** evita que una estructura cambie de manera invisible para otros componentes. La **transparencia referencial** permite sustituir una expresión pura por su resultado: si `f(x)` no depende de estado externo ni produce efectos observables, su valor puede calcularse y probarse de forma aislada.

La evaluación perezosa pospone un cálculo hasta que su resultado sea necesario. Esto permite trabajar con estructuras potencialmente grandes o infinitas, pero puede introducir costos diferidos y consumo de memoria inesperado. Por tanto, conviene distinguir entre el estilo funcional —composición de funciones y control explícito de efectos— y la evaluación perezosa, que es una decisión de estrategia semántica y de implementación. Haskell es una referencia de lenguaje funcional puro con evaluación no estricta y un mecanismo explícito para estructurar entrada/salida (Marlow, 2010).

La pureza no implica que una aplicación completa carezca de efectos: los sistemas necesitan leer entradas, producir salidas y comunicarse con el entorno. El beneficio está en delimitar esos efectos y mantener el resto de los cálculos deterministas y fáciles de probar.

#### 3.4 Lógico y declarativo

En el enfoque lógico se describen relaciones mediante hechos y reglas, y se formulan consultas. Por ejemplo, una base de conocimiento puede expresar qué conexiones existen entre ubicaciones y una consulta pedir una ruta que satisfaga determinadas restricciones. El motor intenta encontrar una sustitución de variables que haga verdadera la consulta.

La **unificación** compara términos y determina si pueden hacerse iguales mediante sustituciones. La **resolución** aplica reglas para derivar consecuencias; en el caso usual de Prolog, las reglas se expresan como cláusulas de Horn. Aunque el programador no escribe cada paso de búsqueda, sí debe entender cómo el orden de las reglas y la estrategia del motor afectan el resultado, el costo y la terminación. Por eso, “declarativo” no significa “sin decisiones de ejecución”, sino que varias de esas decisiones se delegan al sistema.

Este paradigma encaja en sistemas expertos, validación de reglas y búsqueda de soluciones. En una aplicación que además interactúa con dispositivos, puede coexistir con módulos imperativos que efectúan las acciones físicas.

#### 3.5 Concurrente y basado en actores

El modelo de actores trata cada actor como una entidad que recibe mensajes, procesa uno a la vez según su protocolo y puede enviar mensajes o crear otros actores. Al no compartir directamente el estado privado, reduce una fuente importante de condiciones de carrera. La documentación de Erlang describe procesos ligeros y comunicación entre ellos mediante mensajes (Erlang/OTP, s. f.).

El aislamiento no hace automáticamente seguro todo el sistema. Aún hay que definir protocolos, manejar tiempos de espera y decidir qué ocurre cuando un proceso falla o cuando los mensajes se retrasan. Además, la concurrencia puede introducir errores de orden o de coordinación aun sin memoria compartida. El modelo aporta una estructura para contener esos problemas, no una garantía de que desaparezcan.

En un sistema de supervisión de drones, por ejemplo, telemetría, planificación y registro podrían ser componentes aislados que intercambian mensajes tipados. Las decisiones de seguridad deben seguir especificando prioridades y estados de fallo: un mensaje de batería crítica no debería quedar indefinidamente detrás de tareas de menor prioridad.

### 4. Convergencia multiparadigma

Los lenguajes de propósito general modernos combinan estilos porque los problemas reales no se ajustan a una sola abstracción. Python permite procedimientos, clases, funciones de orden superior, generadores y expresiones de colección; que soporte funciones no lo convierte en un lenguaje puramente funcional, pues sus objetos y estructuras mutables siguen siendo centrales. Rust combina control imperativo y propiedad explícita de recursos con iteradores, cierres y patrones de expresión funcional. Su modelo de propiedad y préstamo busca garantizar seguridad de memoria sin depender de un recolector de basura (The Rust Programming Language, s. f.).

Esta convergencia permite elegir una abstracción según el problema: objetos para encapsular componentes, funciones puras para transformar datos, instrucciones imperativas para controlar recursos y mensajes para coordinar tareas concurrentes. Sin embargo, combinar paradigmas también amplía el conjunto de conceptos que un equipo debe dominar. La elección debe evaluarse por claridad, seguridad, costo de ejecución, facilidad de pruebas y experiencia del equipo, no por una jerarquía universal de paradigmas.

| Necesidad del problema | Abstracción que suele ayudar | Precaución |
|---|---|---|
| Secuencia exacta de operaciones sobre hardware | Imperativo / estructural | Mantener acotados los efectos y comprobar estados antes de actuar. |
| Componentes con invariantes y contratos | Objetos e interfaces | Evitar jerarquías de herencia innecesariamente profundas. |
| Transformación repetible de datos | Funciones puras e inmutabilidad | Medir asignaciones y hacer explícitos los efectos de entrada/salida. |
| Reglas y búsqueda de alternativas | Lógico / declarativo | Verificar terminación y costo de la estrategia de búsqueda. |
| Tareas independientes que se comunican | Actores / paso de mensajes | Diseñar protocolos, supervisión, prioridades y recuperación. |

### 5. Síntesis crítica

Los paradigmas representan compromisos distintos sobre quién controla el flujo, dónde reside el estado y cómo se coordinan los componentes. El estilo imperativo ofrece control directo; la POO organiza datos y comportamiento; el funcional limita mutaciones y favorece la composición; el lógico delega la búsqueda a un motor de inferencia; y el modelo de actores aísla componentes concurrentes mediante mensajes.

Ninguno resuelve por sí solo todos los aspectos de un sistema. En particular, los sistemas ciberfísicos necesitan combinar abstracciones de alto nivel con control verificable de efectos: las reglas declarativas pueden expresar condiciones de seguridad, las funciones puras pueden validar lecturas y calcular planes, los objetos pueden encapsular sensores y actuadores, y una arquitectura concurrente puede separar telemetría y supervisión. Las acciones físicas finales, sin embargo, requieren límites, validaciones y mecanismos de contingencia explícitos, independientemente del paradigma elegido.

## Actividad II. Análisis morfológico, sintáctico y benchmarking

### 1. Alcance y criterio

El apartado 3.2 de la guía selecciona explícitamente R, Python, Rust y Mojo. La estructura general del informe, en cambio, menciona Zig, Rust, Python y JavaScript; también cambia el dominio de drones por microredes en una línea. Para resolver la contradicción se sigue el apartado específico de la Actividad II y el enunciado específico de la Actividad III: R, Python, Rust y Mojo; DSL para drones. Esta decisión debe confirmarse con la cátedra antes de la entrega.

El análisis léxico describe cómo se convierten caracteres en tokens; el análisis sintáctico explica cómo esos tokens se agrupan según una gramática. La tokenización de un lenguaje formal se rige por reglas deterministas del lenguaje y no equivale a la segmentación probabilística de texto usada por un modelo de lenguaje.

### 2. Entornos y mecanismo de ejecución

| Lenguaje | Enfoque y ejecución | Construcción analizada |
|---|---|---|
| R | Lenguaje dinámico para estadística y gráficos. La implementación de referencia evalúa expresiones en un entorno de ejecución; sus operaciones vectorizadas pueden evitar bucles interpretados, pero no toda operación en R es vectorizada. | [criba.R](../Codigo/Benchmark/R/criba.R) |
| Python | Lenguaje dinámico de propósito general. CPython compila el fuente a bytecode y lo ejecuta en su máquina virtual. El GIL caracteriza la configuración convencional de CPython, pero esta prueba es monohilo y no mide concurrencia. | [criba.py](../Codigo/Benchmark/Python/criba.py) |
| Rust | Lenguaje de sistemas con tipos estáticos, propiedad y préstamos. Cargo compila la versión `release` a un ejecutable nativo para el target GNU de Linux; la prueba no incluye el tiempo de compilación. | [main.rs](../Codigo/Benchmark/Rust/src/main.rs) y [Cargo.toml](../Codigo/Benchmark/Rust/Cargo.toml) |
| Mojo | Lenguaje de sistemas con sintaxis familiar a Python y compilación basada en MLIR/LLVM (Modular, s. f.-a). Se compila con `mojo build` a un ejecutable nativo en Linux (WSL 2); la prueba no incluye el tiempo de compilación. | [criba.mojo](../Codigo/Benchmark/Mojo/criba.mojo) |

### 3. Análisis morfológico y léxico

#### 3.1 R

- **Identificadores:** distinguen mayúsculas de minúsculas. Normalmente comienzan por una letra o por un punto que no vaya seguido de un dígito; después pueden contener letras, dígitos, puntos y guiones bajos. Los nombres no sintácticos pueden escribirse entre acentos graves.
- **Palabras reservadas:** `if`, `else`, `repeat`, `while`, `function`, `for`, `in`, `next`, `break`, `TRUE`, `FALSE`, `NULL`, `Inf`, `NaN`, `NA`, `NA_integer_`, `NA_real_`, `NA_complex_` y `NA_character_`.
- **Literales:** numéricos decimales y hexadecimales, enteros con sufijo `L`, complejos con sufijo `i`, cadenas entre comillas simples o dobles, valores lógicos y valores especiales como `NULL` y `NA`.
- **Separadores y operadores:** paréntesis, corchetes, llaves, coma y punto y coma; operadores aritméticos, relacionales, lógicos y de asignación como `<-`, `->` y `=`.
- **Elementos ignorados o estructurales:** `#` inicia un comentario de línea. Los espacios separan tokens; las llaves delimitan bloques. El salto de línea suele separar expresiones, aunque puede continuar una expresión incompleta.

La referencia de R describe sus tokens, expresiones, palabras reservadas y estructuras de control (R Core Team, 2026).

#### 3.2 Python

- **Identificadores:** comienzan con `_` o un carácter Unicode válido para inicio de identificador y continúan con caracteres Unicode válidos, dígitos o `_`. Son sensibles a mayúsculas y minúsculas; Python normaliza los identificadores según NFKC.
- **Palabras clave estrictas:** `False`, `None`, `True`, `and`, `as`, `assert`, `async`, `await`, `break`, `class`, `continue`, `def`, `del`, `elif`, `else`, `except`, `finally`, `for`, `from`, `global`, `if`, `import`, `in`, `is`, `lambda`, `nonlocal`, `not`, `or`, `pass`, `raise`, `return`, `try`, `while`, `with` y `yield`. `match`, `case`, `_` y `type` son palabras clave suaves, cuyo significado depende del contexto.
- **Literales:** enteros decimales, binarios, octales y hexadecimales; flotantes con punto o exponente; complejos con `j`; cadenas con comillas simples, dobles o triples, prefijos de formato y secuencias de escape; `True`, `False` y `None`.
- **Separadores y operadores:** `()`, `[]`, `{}`, comas, dos puntos, punto y coma, punto, asignación, operadores aritméticos, relacionales, lógicos y de pertenencia.
- **Elementos ignorados o estructurales:** `#` inicia un comentario de línea. La sangría significativa genera tokens `INDENT` y `DEDENT`; los bloques no requieren llaves, sino una cabecera terminada en `:` y un cuerpo indentado. Los espacios separan tokens y los saltos de línea delimitan instrucciones lógicas.

La referencia oficial especifica la generación de tokens, la sangría y la gramática de sentencias compuestas de Python (Python Software Foundation, s. f.-a, s. f.-b).

#### 3.3 Rust

- **Identificadores:** siguen las clases Unicode XID, con `_` permitido al inicio. Son sensibles a mayúsculas y minúsculas. Los identificadores crudos `r#nombre` permiten usar algunos nombres reservados en posiciones de identificador.
- **Palabras clave:** la referencia distingue estrictas, reservadas y débiles. Estrictas: `as`, `async`, `await`, `break`, `const`, `continue`, `crate`, `dyn`, `else`, `enum`, `extern`, `false`, `fn`, `for`, `if`, `impl`, `in`, `let`, `loop`, `match`, `mod`, `move`, `mut`, `pub`, `ref`, `return`, `self`, `Self`, `static`, `struct`, `super`, `trait`, `true`, `type`, `unsafe`, `use`, `where` y `while`. Reservadas: `abstract`, `become`, `box`, `do`, `final`, `gen`, `macro`, `override`, `priv`, `try`, `typeof`, `unsized`, `virtual` y `yield`. Débiles: `'static`, `macro_rules`, `raw`, `safe` y `union`; su disponibilidad puede depender de la edición.
- **Literales:** enteros en varias bases y con sufijos de tipo, flotantes, booleanos, caracteres, cadenas, cadenas crudas, literales de byte y cadenas C.
- **Separadores y operadores:** paréntesis, corchetes y llaves; comas y punto y coma; operadores aritméticos, de comparación, lógicos, de referencia y de asignación.
- **Elementos ignorados o estructurales:** `//` inicia comentarios de línea y `/* ... */` comentarios de bloque anidables; existen comentarios de documentación. Las llaves delimitan bloques. Una expresión final puede omitir el punto y coma y convertirse en el valor del bloque.

La referencia de Rust distingue las clases de palabras clave y documenta tokens y expresiones de bucle (The Rust Project Developers, s. f.-a, s. f.-b, s. f.-c).

#### 3.4 Mojo

- **Identificadores:** los identificadores regulares comienzan por letra ASCII o `_` y continúan con letras ASCII, dígitos o `_`; distinguen mayúsculas y minúsculas. Los acentos graves permiten identificadores escapados.
- **Palabras clave:** control (`if`, `elif`, `else`, `for`, `while`, `break`, `continue`, `pass`, `return`, `match`, `case`, `with`); errores (`try`, `except`, `finally`, `raise`, `assert`); declaraciones (`def`, `lambda`, `struct`, `trait`, `var`, `ref`); operadores-palabra (`and`, `or`, `not`, `in`, `is`); importación (`import`, `from`, `as`); compilación (`comptime`); declaraciones con restricciones (`raises`, `where`); valores (`True`, `False`, `None`, `Self`); reservadas aún sin uso (`class`, `del`, `fn`, `global`, `nonlocal`, `yield`). `mut`, `out`, `deinit` e `imm` son convenciones de argumentos, no palabras reservadas.
- **Literales:** enteros, flotantes, cadenas, cadenas de plantilla, booleanos, `None` y `Self`.
- **Separadores y operadores:** paréntesis, corchetes, llaves, coma, punto y coma, dos puntos, punto, flecha de tipo de retorno y operadores simbólicos.
- **Elementos ignorados o estructurales:** `#` inicia comentarios de línea. La sangría delimita bloques; las cabeceras compuestas terminan con `:`. Los puntos y coma pueden separar instrucciones simples en una línea, pero no son obligatorios al final.

La referencia de Mojo 1.2.0 especifica identificadores, palabras clave, literales, delimitadores y reglas de sangría (Modular, s. f.-b, s. f.-d).

Los inventarios de palabras clave de Rust y Mojo tienen categorías y reglas contextuales, por lo que la lista debe leerse junto con las referencias oficiales citadas al final. Las versiones documentales consultadas no son idénticas a una especificación congelada del compilador; el entorno del benchmark se registra por separado.

### 4. Estructuras sintácticas observadas

Las siguientes reglas son esquemas simplificados de las estructuras relevantes, no gramáticas completas de cada lenguaje. `suite` representa el cuerpo que acepta cada construcción.

#### Python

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

#### R

```ebnf
if_expr     ::= "if" "(" expr ")" expr ["else" expr]
while_expr  ::= "while" "(" expr ")" expr
for_expr    ::= "for" "(" SYMBOL "in" expr ")" expr
function    ::= "function" "(" formals ")" expr
block       ::= "{" [expr (";" | NEWLINE)?]* "}"
```

R permite que una expresión de control devuelva el valor de la rama ejecutada. Los paréntesis alrededor de la condición y las llaves del bloque hacen explícita la agrupación; una sola expresión puede ocupar el cuerpo sin llaves.

#### Rust

```ebnf
function    ::= "fn" IDENT "(" [parameters] ")" ["->" type] block
if_expr     ::= "if" condition block ["else" (block | if_expr)]
while_expr  ::= "while" condition block
for_expr    ::= "for" pattern "in" expression block
block       ::= "{" statement* [expression] "}"
```

En Rust, `if` y los bucles son expresiones. El cuerpo usa llaves; las instrucciones suelen terminar en `;`, mientras que una expresión final sin `;` puede determinar el valor del bloque. En la criba, el recorrido de candidatos se expresa con `while` y el conteo final con `for`.

#### Mojo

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

### 5. Benchmarking reproducible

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

## Actividad III. Especificación del DSL AERO

### 1. Propósito y límites

**AERO** (Abstracción de Entornos y Rutas Operativas) es una propuesta de lenguaje de dominio específico para describir misiones de drones en un simulador. Su usuario objetivo es un operador que necesita expresar rutas, condiciones y acciones de seguridad sin manipular directamente motores o registros del controlador de vuelo.

Esta especificación es académica: las primitivas son contratos conceptuales con un controlador simulado, no instrucciones para hardware real. No se implementa ni se propone conectar los ejemplos a una aeronave. Un controlador de producción requeriría certificación, análisis de peligros, límites físicos y mecanismos independientes de seguridad.

El lenguaje prioriza legibilidad en español, bloques delimitados por palabras clave, valores con unidades y manejo explícito de lecturas inválidas. La gramática permite analizar el texto en fases: caracteres → tokens → expresiones y sentencias → programa de misión.

### 2. Alfabeto y reglas léxicas

#### 2.1 Alfabeto

El fuente usa caracteres ASCII imprimibles, espacios, tabulaciones y saltos de línea. Las cadenas aceptan caracteres Unicode codificados en UTF-8. Los identificadores regulares se limitan deliberadamente a ASCII para evitar confusiones de normalización entre plataformas.

#### 2.2 Tokens

| Clase | Forma |
|---|---|
| Identificador | `[A-Za-z_][A-Za-z0-9_]*`; sensible a mayúsculas. No puede coincidir con una palabra reservada. |
| Entero | `0` o `[1-9][0-9]*`; no admite separadores de miles. |
| Decimal | `[0-9]+\.[0-9]+`; el punto es el separador decimal. |
| Magnitud | Número seguido, separado por espacio, de una unidad válida: `m`, `m_s`, `porciento`, `V`, `C` o `grados`. |
| Cadena | Texto entre comillas dobles; admite `\"`, `\\`, `\n` y `\t`. |
| Booleano | `verdadero` o `falso`. |
| Operadores aritméticos | `+`, `-`, `*`, `/`. |
| Operadores relacionales | `==`, `!=`, `<`, `<=`, `>`, `>=`. |
| Operadores lógicos | `y`, `o`, `no`; `y` y `o` usan evaluación de cortocircuito. |
| Asignación | `=`. |
| Delimitadores | `(`, `)`, `,`, `;`. |
| Comentario | `#` hasta el final de la línea; se descarta antes del análisis sintáctico. |
| Terminador de sentencia | `;`, obligatorio en asignaciones y llamadas. |
| Bloques | Delimitados por palabras de inicio y cierre (`entonces`/`fin_si`, `hacer`/`fin_mientras`, etc.); la indentación es solo visual. |

Las palabras de unidad son tokens reservados y no se pueden usar como identificadores. Las magnitudes conservan su dimensión en el análisis semántico: por ejemplo, una distancia no puede compararse con una temperatura. La ausencia de unidad se interpreta solo como valor adimensional.

#### 2.3 Palabras reservadas

**Estructura y control:** `mision`, `fin_mision`, `si`, `entonces`, `sino_si`, `sino`, `fin_si`, `mientras`, `hacer`, `fin_mientras`, `repetir`, `hasta`.

**Literales y lógica:** `verdadero`, `falso`, `y`, `o`, `no`.

**Primitivas de vuelo exigidas:** `armar_motores`, `despegar`, `aterrizar_seguro`, `mover_a`, `leer_altitud`, `leer_bateria`, `distancia_obstaculo`, `activar_retorno_base`, `liberar_carga`.

**Primitivas de soporte de esta propuesta:** `desarmar_motores`, `mantener_posicion`, `lectura_valida`, `valor`, `orientacion_estable`, `aterrizaje_confirmado`, `ruta_completada`, `objetivo_alcanzado`, `posicion_x`, `posicion_y`, `proximo_x`, `proximo_y`, `altitud_ruta`, `esperar_segundos`, `registrar_evento`.

### 3. Gramática sintáctica

La gramática es EBNF. `IDENT`, `NUM`, `CADENA` y `UNIDAD` son tokens léxicos. `NL` representa uno o más saltos de línea; no delimita sentencias, pero separa visualmente las palabras de control.

```ebnf
programa       ::= "mision" IDENT "(" [parametros] ")" NL bloque "fin_mision"
parametros     ::= IDENT ("," IDENT)*
bloque          ::= sentencia*
sentencia       ::= asignacion | llamada | condicional | mientras | repetir_hasta
asignacion      ::= IDENT "=" expresion ";"
llamada         ::= llamable "(" [argumentos] ")" ";"
llamable        ::= IDENT | PRIMITIVA ";"
argumentos      ::= expresion ("," expresion)*

condicional     ::= "si" expresion "entonces" NL bloque
                    ("sino_si" expresion "entonces" NL bloque)*
                    ["sino" NL bloque]
                    "fin_si"
mientras        ::= "mientras" expresion "hacer" NL bloque "fin_mientras"
repetir_hasta   ::= "repetir" NL bloque "hasta" expresion ";"

expresion       ::= disyuncion
disyuncion      ::= conjuncion ("o" conjuncion)*
conjuncion      ::= negacion ("y" negacion)*
negacion        ::= ["no"] comparacion
comparacion     ::= suma [("==" | "!=" | "<" | "<=" | ">" | ">=") suma]
suma            ::= producto (("+" | "-") producto)*
producto        ::= unaria (("*" | "/") unaria)*
unaria          ::= ["+" | "-"] primaria
primaria        ::= NUM [UNIDAD] | CADENA | BOOLEANO | IDENT
                  | llamable "(" [argumentos] ")" | "(" expresion ")"
BOOLEANO        ::= "verdadero" | "falso"
PRIMITIVA       ::= palabra reservada de llamada declarada en la sección 2.3
```

`bloque` consume sentencias hasta el terminador esperado por la producción que lo contiene, como `sino`, `fin_si` o `fin_mientras`. `llamable` permite invocar tanto primitivas reservadas como nombres de función; el analizador semántico debe confirmar que cada función exista y tenga la aridad correcta. Los parámetros de misión existen al entrar en ella; una asignación a un nombre local lo crea en su primer uso, y leer una variable antes de asignarla es un error. El tipo y la dimensión de una variable quedan fijados tras su primera asignación. Una implementación debe rechazar operadores relacionales encadenados no parentizados, unidades incompatibles, uso de palabra reservada como identificador y cuerpos sin su palabra de cierre. El orden de precedencia, de menor a mayor, es `o`, `y`, `no`, comparación, suma/resta y multiplicación/división.

### 4. Tipos y contratos de primitivas

| Primitiva | Contrato conceptual |
|---|---|
| `armar_motores()` | Solicita armado solo si el prechequeo simulado está aprobado. |
| `despegar(altitud_m)` | Despega hasta la altitud indicada en metros; requiere motores armados y estimación válida. |
| `aterrizar_seguro()` | Inicia aterrizaje controlado. La misión no debe asumir que el contacto con el suelo ya ocurrió. |
| `mover_a(x, y, z)` | Solicita una posición relativa en metros; el controlador valida límites y evita ejecutar órdenes fuera de la envolvente simulada. |
| `leer_altitud()` | Devuelve `Lectura<Distancia>`; puede ser inválida. |
| `leer_bateria()` | Devuelve `Lectura<Porcentaje>`; puede ser inválida. |
| `distancia_obstaculo()` | Devuelve `Lectura<Distancia>` al obstáculo más cercano; puede ser inválida. |
| `lectura_valida(x)` / `valor(x)` | La primera verifica disponibilidad y rango. `valor(x)` solo es legal en una rama que haya comprobado validez. |
| `activar_retorno_base()` | Solicita RTL al controlador simulado; no sustituye la verificación de telemetría ni la gestión de fallos. |
| `liberar_carga()` | Libera la carga útil únicamente tras validación de objetivo y estabilidad. |
| `desarmar_motores()` | Solo se acepta cuando el controlador confirma el aterrizaje o que el dron permanece en tierra. |
| `mantener_posicion()` | Solicita espera estacionaria dentro de límites simulados. |
| `orientacion_estable()` | Informa si la estimación de orientación cumple los límites del escenario. |
| `aterrizaje_confirmado()` / `ruta_completada()` | Consultas booleanas del estado confirmado por el simulador. |
| `objetivo_alcanzado()` | Informa si la posición y tolerancia del objetivo de misión se confirmaron. |
| `posicion_x()`, `posicion_y()`, `proximo_x()`, `proximo_y()`, `altitud_ruta()` | Devuelven coordenadas o altura planificada en metros. |
| `esperar_segundos(t)` | Espera un intervalo de tiempo simulado sin emitir una maniobra ni desarmar motores. |
| `registrar_evento(texto)` | Añade un evento al registro de misión; no cambia el estado de vuelo. |

Una implementación debe aplicar cortocircuito en `y` y `o`, propagar estados de lectura inválida y prohibir usar `valor(lectura)` antes de validar esa lectura. Las llamadas de vuelo no garantizan por sí solas que una maniobra sea segura: el controlador simulado conserva la autoridad para rechazar una orden.

### 5. Programa A: evasión de obstáculos y batería crítica

El programa hace un prechequeo antes de armar y despegar, y comprueba batería y distancia en cada iteración. Ante lecturas inválidas o batería menor que 18 %, detiene la ruta ordinaria y solicita retorno. Si el obstáculo está a menos de 3,5 m, mantiene posición, intenta ganar altura y vuelve a medir; si la ruta sigue bloqueada, pide RTL. Tras solicitar aterrizaje o retorno, mantiene el controlador activo hasta confirmar el contacto antes de desarmar.

```text
mision patrulla_segura()
    bateria = leer_bateria();
    despeje = distancia_obstaculo();

    si no lectura_valida(bateria) o no lectura_valida(despeje) entonces
        registrar_evento("Prechequeo invalido; no despegar");
        desarmar_motores();
    sino_si valor(bateria) < 30 porciento entonces
        registrar_evento("Bateria insuficiente para patrulla");
        desarmar_motores();
    sino_si valor(despeje) < 5 m entonces
        registrar_evento("Despeje inicial insuficiente");
        desarmar_motores();
    sino
        armar_motores();
        despegar(8 m);
        mision_activa = verdadero;

        mientras mision_activa hacer
            bateria = leer_bateria();
            distancia = distancia_obstaculo();

            si no lectura_valida(bateria) entonces
                registrar_evento("Telemetria de bateria invalida; cancelar patrulla");
                activar_retorno_base();
                mision_activa = falso;
            sino_si valor(bateria) < 18 porciento entonces
                registrar_evento("Bateria critica; retorno prioritario");
                activar_retorno_base();
                mision_activa = falso;
            sino_si no lectura_valida(distancia) entonces
                registrar_evento("Sensor de proximidad invalido; detener ruta");
                activar_retorno_base();
                mision_activa = falso;
            sino_si ruta_completada() entonces
                aterrizar_seguro();
                mision_activa = falso;
            sino_si valor(distancia) < 3.5 m entonces
                registrar_evento("Obstaculo cercano; iniciar evasion vertical");
                mantener_posicion();
                altitud = leer_altitud();

                si no lectura_valida(altitud) entonces
                    registrar_evento("Altitud invalida durante evasion");
                    activar_retorno_base();
                    mision_activa = falso;
                sino
                    mover_a(posicion_x(), posicion_y(), valor(altitud) + 1.0 m);
                    distancia = distancia_obstaculo();

                    si no lectura_valida(distancia) o valor(distancia) < 3.5 m entonces
                        registrar_evento("Evasion no confirmada; solicitar RTL");
                        activar_retorno_base();
                        mision_activa = falso;
                    fin_si
                fin_si
            sino
                mover_a(proximo_x(), proximo_y(), altitud_ruta());
            fin_si
        fin_mientras

        mientras no aterrizaje_confirmado() hacer
            esperar_segundos(0.5);
        fin_mientras
        desarmar_motores();
    fin_si
fin_mision
```

### 6. Programa B: entrega bajo condiciones variables

El ejemplo exige batería inicial de al menos 40 % y despeje de al menos 5 m antes de armar. En ruta, una batería menor que 25 %, lecturas inválidas, tres observaciones consecutivas de bloqueo o inestabilidad persistente cancelan la entrega y solicitan RTL. La liberación solo ocurre con objetivo alcanzado y orientación estable.

```text
mision entrega_controlada(destino_x, destino_y, altitud_objetivo, punto_espera_x, punto_espera_y, altitud_espera)
    bateria = leer_bateria();
    despeje = distancia_obstaculo();

    si no lectura_valida(bateria) o no lectura_valida(despeje) entonces
        registrar_evento("Prechequeo invalido; no despegar");
        desarmar_motores();
    sino_si valor(bateria) < 40 porciento entonces
        registrar_evento("Bateria insuficiente para entrega");
        desarmar_motores();
    sino_si valor(despeje) < 5 m entonces
        registrar_evento("Despeje inicial insuficiente");
        desarmar_motores();
    sino
        armar_motores();
        despegar(8 m);
        mision_activa = verdadero;
        bloqueos = 0;
        aproximaciones_inestables = 0;

        mientras mision_activa hacer
            bateria = leer_bateria();
            despeje = distancia_obstaculo();

            si no lectura_valida(bateria) o no lectura_valida(despeje) entonces
                registrar_evento("Lectura invalida en vuelo; abortar entrega");
                activar_retorno_base();
                mision_activa = falso;
            sino_si valor(bateria) < 25 porciento entonces
                registrar_evento("Margen energetico insuficiente");
                activar_retorno_base();
                mision_activa = falso;
            sino_si valor(despeje) < 3.5 m entonces
                bloqueos = bloqueos + 1;
                mantener_posicion();

                si bloqueos >= 3 entonces
                    registrar_evento("Bloqueo persistente; usar ruta alternativa");
                    activar_retorno_base();
                    mision_activa = falso;
                fin_si
            sino
                bloqueos = 0;
                mover_a(destino_x, destino_y, altitud_objetivo);

                si objetivo_alcanzado() entonces
                    si orientacion_estable() entonces
                        liberar_carga();
                        registrar_evento("Entrega confirmada");
                        mover_a(punto_espera_x, punto_espera_y, altitud_espera);
                        aterrizar_seguro();
                        mision_activa = falso;
                    sino
                        aproximaciones_inestables = aproximaciones_inestables + 1;
                        mantener_posicion();

                        si aproximaciones_inestables >= 3 entonces
                            registrar_evento("Inestabilidad persistente; abortar entrega");
                            activar_retorno_base();
                            mision_activa = falso;
                        fin_si
                    fin_si
                fin_si
            fin_si
        fin_mientras

        mientras no aterrizaje_confirmado() hacer
            esperar_segundos(0.5);
        fin_mientras
        desarmar_motores();
    fin_si
fin_mision
```

### 7. Decisiones y límites de la propuesta

- Los nombres y bloques en español reducen la distancia entre la intención del operador y la misión expresada; las unidades y los tipos de lectura hacen visibles dos fuentes frecuentes de error.
- Las palabras de cierre explícitas simplifican la lectura de bloques anidados, aunque producen más tokens que la indentación de Python o Mojo.
- La propuesta no tiene lexer, parser, type checker ni runtime implementados. Los dos programas son especificaciones de sintaxis y flujo de control, no ejecutables.
- Para convertir AERO en un prototipo habría que definir tipos con unidades, errores de análisis, semántica temporal de las lecturas, transiciones de estado de armado y desarmado, e invariantes verificables del simulador antes de conectar cualquier interfaz física.

## Conclusiones

La comparación conceptual muestra que cada paradigma organiza de manera distinta el estado, el control y la composición, y que los lenguajes de propósito general combinan varios enfoques. El análisis léxico y sintáctico hace visible cómo estas decisiones se expresan en tokens, bloques, funciones y estructuras de control.

En el benchmark ejecutado, Rust obtuvo el menor tiempo medio, seguido de Mojo, Python y R; esta observación corresponde únicamente a la criba implementada, al equipo registrado y a la configuración indicada. La ejecución incluye el inicio del proceso, excluye la compilación de Rust y Mojo y no permite inferir el rendimiento de otros algoritmos o cargas.

AERO ilustra cómo un DSL puede acercar la sintaxis al dominio de una misión y hacer explícitos unidades, lecturas inválidas y estados de seguridad. Sus ejemplos son especificaciones para simulación y no sustituyen un analizador, una implementación ni la validación de un sistema de vuelo real.

## Uso de herramientas de inteligencia artificial

Se utilizó asistencia de IA para apoyar la redacción, el análisis de sintaxis y la construcción de código y ejemplos. De acuerdo con la guía de la asignatura, la responsabilidad de revisar la exactitud conceptual, validar la ejecución y poder defender cada decisión recae en el equipo autor. Antes de entregar, sus integrantes deben comprobar las fuentes, completar sus datos y revisar la versión final.

## Referencias

Erlang/OTP. (s. f.). *Processes*. Erlang System Documentation. https://www.erlang.org/doc/system/ref_man_processes.html

Marlow, S. (Ed.). (2010). *Haskell 2010 language report*. https://www.haskell.org/definition/haskell2010.pdf

Modular. (s. f.-a). *Mojo language reference*. https://mojolang.org/docs/reference/

Modular. (s. f.-b). *Mojo identifiers, keywords, and conventions reference*. https://mojolang.org/docs/reference/keywords/

Modular. (s. f.-c). *Mojo lexical structure reference*. https://mojolang.org/docs/reference/lexical-structure/

Python Software Foundation. (s. f.-a). *Compound statements*. Python 3.14 language reference. https://docs.python.org/3/reference/compound_stmts.html

Python Software Foundation. (s. f.-b). *Lexical analysis*. Python 3.14 language reference. https://docs.python.org/3/reference/lexical_analysis.html

R Core Team. (2026). *R language definition* (R 4.6.2). https://cran.r-project.org/doc/manuals/r-release/R-lang.html

Scott, M. L. (2015). *Programming language pragmatics* (4.ª ed.). Morgan Kaufmann.

Sebesta, R. W. (2016). *Concepts of programming languages* (11.ª ed.). Pearson.

The Rust Programming Language. (s. f.). *Understanding ownership*. Rust Documentation. https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html

The Rust Project Developers. (s. f.-a). *Keywords*. The Rust Reference. https://doc.rust-lang.org/reference/keywords.html

The Rust Project Developers. (s. f.-b). *Loops and other breakable expressions*. The Rust Reference. https://doc.rust-lang.org/reference/expressions/loop-expr.html

The Rust Project Developers. (s. f.-c). *Tokens*. The Rust Reference. https://doc.rust-lang.org/reference/tokens.html
