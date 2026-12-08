# Actividad I. Matriz descriptiva y análisis de paradigmas

## 1. Criterio de análisis

Un paradigma de programación es una forma de organizar y expresar la solución de un problema: determina qué abstracciones ofrece el lenguaje y cómo se representan el estado, el control y la composición del programa. Los paradigmas no son categorías excluyentes de lenguajes. Un mismo lenguaje puede permitir varios estilos, aunque algunas de sus construcciones y convenciones hagan más natural uno que otro (Sebesta, 2016; Scott, 2015).

La comparación siguiente considera el modelo de cómputo, el papel del estado, el control del flujo, las abstracciones principales y los compromisos de cada enfoque. Los ejemplos son orientativos: no implican que un lenguaje solo admita el paradigma con el que se asocia habitualmente.

## 2. Matriz comparativa

| Paradigma | Modelo de cómputo y abstracción | Estado, control y efectos | Ventajas | Costos y riesgos | Ejemplos representativos |
|---|---|---|---|---|---|
| **Imperativo / estructural** | El programa describe una secuencia de instrucciones que transforma el estado. La programación estructurada organiza el flujo con secuencia, selección y repetición, en vez de depender de saltos arbitrarios. | El flujo lo determina explícitamente el programador. Las variables suelen poder cambiar y las operaciones pueden producir efectos observables, como modificar memoria, archivos o dispositivos. | Es directo para describir algoritmos paso a paso, controladores y operaciones cercanas al hardware. Facilita razonar sobre el orden de las acciones y, en muchos entornos, ofrece control detallado de recursos. | El estado mutable compartido y los efectos ocultos dificultan el razonamiento local, las pruebas y el paralelismo. Los errores pueden depender del orden de ejecución o de una actualización olvidada. | C, Fortran y los bloques imperativos presentes en Python, Rust y otros lenguajes multiparadigma. |
| **Orientado a objetos (POO)** | El sistema se modela como objetos que combinan datos y operaciones. La encapsulación protege invariantes; el polimorfismo permite usar una interfaz común con implementaciones distintas. | El estado normalmente pertenece a objetos y cambia mediante sus operaciones. El despacho dinámico decide qué implementación ejecutar según el tipo concreto. El flujo suele ser imperativo, aunque los objetos pueden colaborar mediante mensajes o llamadas. | Agrupa responsabilidades, permite sustituir implementaciones y modela dominios con entidades e invariantes. Las interfaces y el polimorfismo facilitan extender sistemas sin acoplar cada cliente a una clase concreta. | La herencia profunda puede acoplar subclases a detalles de implementación; el estado mutable y los efectos compartidos aumentan la complejidad. La POO no exige herencia: la composición suele permitir reutilizar comportamientos con menos acoplamiento. | Smalltalk, Java y C#; clases en Python; encapsulación y polimorfismo mediante estructuras, métodos y traits en Rust, que no tiene clases ni herencia clásica. |
| **Funcional** | El cómputo se expresa mediante evaluación y composición de funciones. Las funciones de primera clase pueden pasarse como datos, retornarse y almacenarse; las funciones de orden superior reciben o producen otras funciones. | Se favorece la inmutabilidad y la transparencia referencial: una expresión pura puede sustituirse por su valor sin cambiar el comportamiento. Esto reduce efectos colaterales y facilita pruebas y razonamiento. La evaluación perezosa es una estrategia disponible en algunos lenguajes, no una propiedad obligatoria de todo lenguaje funcional. | La ausencia de mutaciones inesperadas facilita la composición, las pruebas y la concurrencia. Las transformaciones sobre colecciones pueden expresarse declarativamente y reutilizarse. | Modelar entrada/salida y otros efectos requiere abstraerlos explícitamente o usar mecanismos del lenguaje. La evaluación perezosa puede complicar la estimación del consumo de memoria o del momento en que ocurre un cálculo; no siempre es más eficiente. | Haskell, Elm y Clojure; características funcionales en Rust, Python y JavaScript. |
| **Lógico / declarativo** | El programa expresa hechos y relaciones; una consulta pregunta si una relación se cumple o qué valores satisfacen una condición. En Prolog, la unificación intenta hacer compatibles términos y la resolución busca derivar una respuesta a partir de reglas, típicamente cláusulas de Horn. | El programador describe qué relaciones deben cumplirse y delega al motor gran parte de la búsqueda y el orden de evaluación. No desaparece todo control: el orden de las cláusulas, la búsqueda y el retroceso pueden afectar rendimiento y terminación. | Es expresivo para problemas de reglas, restricciones, relaciones y búsqueda combinatoria. La especificación puede aproximarse al dominio del problema y separar la relación buscada de los pasos de ejecución. | El orden de búsqueda puede producir costos impredecibles; una regla recursiva mal planteada puede no terminar. Para problemas muy operativos, el flujo implícito puede ser menos intuitivo que un algoritmo paso a paso. | Prolog y lenguajes de reglas o de restricciones. |
| **Concurrente / basado en actores** | La computación se divide en entidades concurrentes (actores o procesos) que reciben mensajes y realizan acciones de forma independiente. Un actor puede mantener estado privado y responder a mensajes, sin exponerlo como memoria compartida. | El aislamiento y el paso de mensajes reducen las carreras causadas por lecturas y escrituras concurrentes sobre el mismo estado. El orden entre mensajes de actores distintos y los fallos siguen requiriendo diseño explícito; el modelo no elimina todos los errores de concurrencia. | Favorece la escalabilidad, la distribución y la tolerancia a fallos. El aislamiento ayuda a evitar interferencias entre componentes y hace más explícitos los límites de comunicación. | La comunicación asíncrona introduce problemas de coordinación, supervisión, orden y recuperación. Los mensajes pueden llegar tarde, acumularse o no producir el resultado esperado si el protocolo está mal diseñado. | Erlang/OTP y sistemas que adoptan actores o procesos ligeros con comunicación por mensajes. |

## 3. Análisis por paradigma

### 3.1 Imperativo y estructural

En el paradigma imperativo, resolver un problema significa especificar una transformación de estado mediante instrucciones ordenadas. Una asignación como `contador = contador + 1` modifica el estado; una condición y un bucle determinan qué instrucciones se ejecutan y cuántas veces. Por ello, el orden es parte esencial del significado del programa.

La programación estructurada refina este enfoque organizando el flujo con bloques, decisiones y ciclos. No elimina la mutabilidad ni los efectos secundarios, pero favorece una estructura de control más local y legible. Este estilo resulta natural cuando cada paso corresponde a una acción física o de sistema; por ejemplo, leer un sensor, validar su valor y emitir una orden al actuador.

La principal dificultad aparece cuando múltiples componentes modifican el mismo estado. El resultado depende entonces de quién escribe, cuándo lo hace y qué valores observa cada operación. La disciplina de modularizar y limitar el estado reduce el problema, pero no cambia la base imperativa del modelo.

### 3.2 Orientado a objetos

La POO organiza el sistema alrededor de objetos que agrupan estado y comportamiento. La **encapsulación** controla el acceso al estado; la **abstracción** expone las operaciones relevantes sin exigir conocer su implementación; y el **polimorfismo** permite que objetos de tipos distintos respondan a una interfaz común.

Herencia y composición no son equivalentes. La herencia establece una relación entre tipos y puede permitir reutilizar o especializar comportamiento, pero también crea dependencias entre la clase base y sus subclases. La composición construye un objeto combinando otros objetos que cumplen responsabilidades acotadas; suele ser preferible cuando la relación es “tiene un” o cuando se quiere cambiar una estrategia sin alterar una jerarquía.

La POO es útil para sistemas con componentes que mantienen invariantes y ofrecen operaciones claras. No garantiza por sí sola buen diseño: clases demasiado grandes, jerarquías rígidas o estado compartido sin control pueden volver el sistema difícil de modificar.

### 3.3 Funcional

En programación funcional, las funciones son valores que pueden componerse y reutilizarse. La **inmutabilidad** evita que una estructura cambie de manera invisible para otros componentes. La **transparencia referencial** permite sustituir una expresión pura por su resultado: si `f(x)` no depende de estado externo ni produce efectos observables, su valor puede calcularse y probarse de forma aislada.

La evaluación perezosa pospone un cálculo hasta que su resultado sea necesario. Esto permite trabajar con estructuras potencialmente grandes o infinitas, pero puede introducir costos diferidos y consumo de memoria inesperado. Por tanto, conviene distinguir entre el estilo funcional —composición de funciones y control explícito de efectos— y la evaluación perezosa, que es una decisión de estrategia semántica y de implementación. Haskell es una referencia de lenguaje funcional puro con evaluación no estricta y un mecanismo explícito para estructurar entrada/salida (Marlow, 2010).

La pureza no implica que una aplicación completa carezca de efectos: los sistemas necesitan leer entradas, producir salidas y comunicarse con el entorno. El beneficio está en delimitar esos efectos y mantener el resto de los cálculos deterministas y fáciles de probar.

### 3.4 Lógico y declarativo

En el enfoque lógico se describen relaciones mediante hechos y reglas, y se formulan consultas. Por ejemplo, una base de conocimiento puede expresar qué conexiones existen entre ubicaciones y una consulta pedir una ruta que satisfaga determinadas restricciones. El motor intenta encontrar una sustitución de variables que haga verdadera la consulta.

La **unificación** compara términos y determina si pueden hacerse iguales mediante sustituciones. La **resolución** aplica reglas para derivar consecuencias; en el caso usual de Prolog, las reglas se expresan como cláusulas de Horn. Aunque el programador no escribe cada paso de búsqueda, sí debe entender cómo el orden de las reglas y la estrategia del motor afectan el resultado, el costo y la terminación. Por eso, “declarativo” no significa “sin decisiones de ejecución”, sino que varias de esas decisiones se delegan al sistema.

Este paradigma encaja en sistemas expertos, validación de reglas y búsqueda de soluciones. En una aplicación que además interactúa con dispositivos, puede coexistir con módulos imperativos que efectúan las acciones físicas.

### 3.5 Concurrente y basado en actores

El modelo de actores trata cada actor como una entidad que recibe mensajes, procesa uno a la vez según su protocolo y puede enviar mensajes o crear otros actores. Al no compartir directamente el estado privado, reduce una fuente importante de condiciones de carrera. La documentación de Erlang describe procesos ligeros y comunicación entre ellos mediante mensajes (Erlang/OTP, s. f.).

El aislamiento no hace automáticamente seguro todo el sistema. Aún hay que definir protocolos, manejar tiempos de espera y decidir qué ocurre cuando un proceso falla o cuando los mensajes se retrasan. Además, la concurrencia puede introducir errores de orden o de coordinación aun sin memoria compartida. El modelo aporta una estructura para contener esos problemas, no una garantía de que desaparezcan.

En un sistema de supervisión de drones, por ejemplo, telemetría, planificación y registro podrían ser componentes aislados que intercambian mensajes tipados. Las decisiones de seguridad deben seguir especificando prioridades y estados de fallo: un mensaje de batería crítica no debería quedar indefinidamente detrás de tareas de menor prioridad.

## 4. Convergencia multiparadigma

Los lenguajes de propósito general modernos combinan estilos porque los problemas reales no se ajustan a una sola abstracción. Python permite procedimientos, clases, funciones de orden superior, generadores y expresiones de colección; que soporte funciones no lo convierte en un lenguaje puramente funcional, pues sus objetos y estructuras mutables siguen siendo centrales. Rust combina control imperativo y propiedad explícita de recursos con iteradores, cierres y patrones de expresión funcional. Su modelo de propiedad y préstamo busca garantizar seguridad de memoria sin depender de un recolector de basura (The Rust Programming Language, s. f.).

Esta convergencia permite elegir una abstracción según el problema: objetos para encapsular componentes, funciones puras para transformar datos, instrucciones imperativas para controlar recursos y mensajes para coordinar tareas concurrentes. Sin embargo, combinar paradigmas también amplía el conjunto de conceptos que un equipo debe dominar. La elección debe evaluarse por claridad, seguridad, costo de ejecución, facilidad de pruebas y experiencia del equipo, no por una jerarquía universal de paradigmas.

| Necesidad del problema | Abstracción que suele ayudar | Precaución |
|---|---|---|
| Secuencia exacta de operaciones sobre hardware | Imperativo / estructural | Mantener acotados los efectos y comprobar estados antes de actuar. |
| Componentes con invariantes y contratos | Objetos e interfaces | Evitar jerarquías de herencia innecesariamente profundas. |
| Transformación repetible de datos | Funciones puras e inmutabilidad | Medir asignaciones y hacer explícitos los efectos de entrada/salida. |
| Reglas y búsqueda de alternativas | Lógico / declarativo | Verificar terminación y costo de la estrategia de búsqueda. |
| Tareas independientes que se comunican | Actores / paso de mensajes | Diseñar protocolos, supervisión, prioridades y recuperación. |

## 5. Síntesis crítica

Los paradigmas representan compromisos distintos sobre quién controla el flujo, dónde reside el estado y cómo se coordinan los componentes. El estilo imperativo ofrece control directo; la POO organiza datos y comportamiento; el funcional limita mutaciones y favorece la composición; el lógico delega la búsqueda a un motor de inferencia; y el modelo de actores aísla componentes concurrentes mediante mensajes.

Ninguno resuelve por sí solo todos los aspectos de un sistema. En particular, los sistemas ciberfísicos necesitan combinar abstracciones de alto nivel con control verificable de efectos: las reglas declarativas pueden expresar condiciones de seguridad, las funciones puras pueden validar lecturas y calcular planes, los objetos pueden encapsular sensores y actuadores, y una arquitectura concurrente puede separar telemetría y supervisión. Las acciones físicas finales, sin embargo, requieren límites, validaciones y mecanismos de contingencia explícitos, independientemente del paradigma elegido.

## Referencias

Erlang/OTP. (s. f.). *Processes*. Erlang System Documentation. https://www.erlang.org/doc/system/ref_man_processes.html

Marlow, S. (Ed.). (2010). *Haskell 2010 language report*. https://www.haskell.org/definition/haskell2010.pdf

Scott, M. L. (2015). *Programming language pragmatics* (4.ª ed.). Morgan Kaufmann.

Sebesta, R. W. (2016). *Concepts of programming languages* (11.ª ed.). Pearson.

The Rust Programming Language. (s. f.). *Understanding ownership*. Rust Documentation. https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html
