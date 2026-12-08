# Actividad III. Especificación del DSL AERO

## 1. Propósito y límites

**AERO** (Abstracción de Entornos y Rutas Operativas) es una propuesta de lenguaje de dominio específico para describir misiones de drones en un simulador. Su usuario objetivo es un operador que necesita expresar rutas, condiciones y acciones de seguridad sin manipular directamente motores o registros del controlador de vuelo.

Esta especificación es académica: las primitivas son contratos conceptuales con un controlador simulado, no instrucciones para hardware real. No se implementa ni se propone conectar los ejemplos a una aeronave. Un controlador de producción requeriría certificación, análisis de peligros, límites físicos y mecanismos independientes de seguridad.

El lenguaje prioriza legibilidad en español, bloques delimitados por palabras clave, valores con unidades y manejo explícito de lecturas inválidas. La gramática permite analizar el texto en fases: caracteres → tokens → expresiones y sentencias → programa de misión.

## 2. Alfabeto y reglas léxicas

### 2.1 Alfabeto

El fuente usa caracteres ASCII imprimibles, espacios, tabulaciones y saltos de línea. Las cadenas aceptan caracteres Unicode codificados en UTF-8. Los identificadores regulares se limitan deliberadamente a ASCII para evitar confusiones de normalización entre plataformas.

### 2.2 Tokens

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

### 2.3 Palabras reservadas

**Estructura y control:** `mision`, `fin_mision`, `si`, `entonces`, `sino_si`, `sino`, `fin_si`, `mientras`, `hacer`, `fin_mientras`, `repetir`, `hasta`.

**Literales y lógica:** `verdadero`, `falso`, `y`, `o`, `no`.

**Primitivas de vuelo exigidas:** `armar_motores`, `despegar`, `aterrizar_seguro`, `mover_a`, `leer_altitud`, `leer_bateria`, `distancia_obstaculo`, `activar_retorno_base`, `liberar_carga`.

**Primitivas de soporte de esta propuesta:** `desarmar_motores`, `mantener_posicion`, `lectura_valida`, `valor`, `orientacion_estable`, `aterrizaje_confirmado`, `ruta_completada`, `objetivo_alcanzado`, `posicion_x`, `posicion_y`, `proximo_x`, `proximo_y`, `altitud_ruta`, `esperar_segundos`, `registrar_evento`.

## 3. Gramática sintáctica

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

## 4. Tipos y contratos de primitivas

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

## 5. Programa A: evasión de obstáculos y batería crítica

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

## 6. Programa B: entrega bajo condiciones variables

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

## 7. Decisiones y límites de la propuesta

- Los nombres y bloques en español reducen la distancia entre la intención del operador y la misión expresada; las unidades y los tipos de lectura hacen visibles dos fuentes frecuentes de error.
- Las palabras de cierre explícitas simplifican la lectura de bloques anidados, aunque producen más tokens que la indentación de Python o Mojo.
- La propuesta no tiene lexer, parser, type checker ni runtime implementados. Los dos programas son especificaciones de sintaxis y flujo de control, no ejecutables.
- Para convertir AERO en un prototipo habría que definir tipos con unidades, errores de análisis, semántica temporal de las lecturas, transiciones de estado de armado y desarmado, e invariantes verificables del simulador antes de conectar cualquier interfaz física.
