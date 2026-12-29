# language: es
Característica: Ruta de vida del servicio

  El observador comprueba si el proceso del servicio está en ejecución a través de la ruta de vida, sin autenticación y sin consultar dependencias.

  @RF-01 @RF-02
  Escenario: Servicio vivo responde con éxito sin autenticación
    Dado el proceso del servicio está en ejecución
    Cuando se consulta la ruta de vida sin credenciales
    Entonces el sistema responde con éxito
    Y el cuerpo indica que el proceso está vivo

  @RF-02
  Escenario: Cien consultas, al menos noventa y cinco responden en menos de doscientos milisegundos
    Dado el proceso del servicio está en ejecución
    Cuando se consultan 100 veces la ruta de vida
    Entonces al menos 95 respuestas llegan en menos de 200 ms

  @RF-03
  Escenario: Consultas repetidas mientras está vivo siempre responden con éxito
    Dado el proceso del servicio está en ejecución
    Cuando se consulta la ruta de vida 10 veces seguidas
    Entonces el sistema responde con éxito en las 10 consultas

  @RF-04 @error
  Escenario: Proceso caído no responde con éxito (silencio)
    Dado el proceso del servicio no está en ejecución
    Cuando se consulta la ruta de vida
    Entonces el sistema no responde con éxito

  @RF-05
  Escenario: Respuesta opaca sin versión, ni dependencias, ni estado interno
    Dado el proceso del servicio está en ejecución
    Cuando se consulta la ruta de vida
    Entonces la respuesta contiene solo el estado "vivo" y ningún otro dato

  @RF-06
  Escenario: Vida independiente de la base de datos
    Dado el proceso del servicio está en ejecución
    Y la base de datos no está disponible
    Cuando se consulta la ruta de vida
    Entonces el sistema responde con éxito indicando que el proceso está vivo

  @RF-07
  Escenario: Petición de vida sin efectos secundarios
    Dado el proceso del servicio está en ejecución
    Cuando se consulta la ruta de vida 1000 veces seguidas
    Entonces el proceso sigue en ejecución
    Y el estado del servicio no cambia por las consultas
