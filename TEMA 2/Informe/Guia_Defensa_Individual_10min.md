# Guía para la defensa individual (máximo 10 minutos)

Esta pauta ayuda a preparar una exposición individual; no sustituye el dominio del informe ni el video final. Cada integrante debe adaptarla a la actividad que pueda justificar con mayor profundidad.

| Tiempo | Contenido | Evidencia sugerida |
|---|---|---|
| 0:00–0:40 | Presentar el problema: paradigmas, sintaxis y eficiencia de lenguajes; anticipar las tres actividades. | Portada y propósito del informe. |
| 0:40–2:00 | Explicar una comparación de paradigmas y un caso de convergencia multiparadigma. | Matriz de la Actividad I; usar un ejemplo propio, no leer la tabla. |
| 2:00–5:00 | Explicar la criba: marcas, múltiplos desde `p²`, conteo y resultado correcto. Contrastar la representación y el flujo de control en Python, R y Rust. | Código fuente de una implementación y CSV con `N = 10 000 000`, cinco corridas y conteo `664 579`. |
| 5:00–6:20 | Diferenciar análisis léxico y sintáctico con un ejemplo: tokens de indentación en Python frente a bloques con llaves en Rust o R. | Sección de morfología y esquema EBNF de la Actividad II. |
| 6:20–8:40 | Explicar AERO: alfabeto, palabras reservadas, precedencia, gramática de `si`/`mientras` y validación de lecturas antes de usar sus valores. | Fragmentos de los programas A y B; destacar umbrales, retorno y confirmación de aterrizaje. |
| 8:40–9:30 | Presentar resultados y límites: mediciones específicas del equipo, entorno WSL 2 y diferencias internas de la guía. | Tabla de resultados y nota de alcance del informe. |
| 9:30–10:00 | Cerrar con una conclusión sobre la relación entre diseño del lenguaje, claridad y ejecución. | Una idea final, sin añadir resultados no medidos. |

## Preguntas que conviene poder responder

- ¿Qué diferencia a un token de una regla sintáctica? ¿Cómo se usan `INDENT` y `DEDENT` en Python?
- ¿Por qué la media de Rust no demuestra que siempre sea más rápido? ¿Qué queda fuera de las mediciones?
- ¿Por qué el contador de memoria de R se mide con `Rterm.exe` en Windows?
- ¿Qué implicaciones tiene compilar Rust en modo `release` frente a ejecutar un intérprete?
- ¿Por qué Mojo se midió en WSL 2 y por qué los cuatro lenguajes deben medirse en el mismo entorno?
- ¿Qué evita el tipo `Lectura<T>` de AERO y por qué el simulador mantiene autoridad sobre una orden?

## Lista de control de grabación

- Mantener rostro visible durante toda la exposición, con encuadre y luz suficientes.
- Comprobar micrófono, volumen y ausencia de ruido antes de grabar.
- Mantener el tiempo por debajo de diez minutos y ensayar el cambio entre explicación y evidencia.
- Poder explicar con palabras propias cada algoritmo, regla gramatical, cifra y limitación presentada.
