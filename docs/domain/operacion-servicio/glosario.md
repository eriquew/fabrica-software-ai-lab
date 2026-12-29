# Glosario — operacion-servicio

Lenguaje ubicuo del contexto. Cada término incluye definición y ejemplo.

| Término | Definición | Ejemplo |
|---|---|---|
| **Vida** | Propiedad de un servicio de que su proceso está en ejecución y responde a una petición de comprobación. | La ruta de vida responde con éxito mientras el proceso esté arriba. |
| **Ruta de vida** | Punto de acceso fijo, accesible sin autenticación, que indica si el proceso está vivo. | La ruta de vida del servicio. |
| **Sonda** | Petición periódica que el observador hace a la ruta de vida. | El observador consulta la ruta de vida cada N segundos (intervalo por fijar). |
| **Observador** | Sistema externo que comprueba la vida y decide si reinicia el contenedor. | El observador externo (fuera de alcance de #14). |
| **Silencio** | Comportamiento observable de una instancia muerta: no responde a la sonda. Es la única señal de caída desde este servicio. | La instancia no contesta y el observador cuenta fallos seguidos. |
| **Opacidad (RD-1)** | La respuesta de la ruta de vida no expone versión, nombres de dependencias ni estado interno. | Cuerpo `{ "estado": "vivo" }`; nada de versión ni de base de datos. |
| **Independencia de dependencias (RD-2)** | La comprobación de vida no consulta bases de datos, caché ni servicios externos. | Si la base de datos cae, las instancias vivas no se reinician en cadena. |
| **Sin efectos (RD-3)** | La petición de vida no tiene efectos secundarios: no escribe ni muta estado. | Repetir la petición 1000 veces no cambia nada. |
| **Salud** | Término ambiguo: suele implicar verificar dependencias (*readiness*). No es canónico aquí; queda fuera de alcance de #14. | — |
| **Intervalo de sonda** | Parámetro del observador (tiempo entre peticiones). Fuera de este contexto. | Pendiente de fijar en el issue de plataforma. |
| **Umbral de fallos tolerados** | Parámetro del observador (fallos seguidos antes de reiniciar). Fuera de este contexto. | Pendiente de fijar en el issue de plataforma. |
| **Tiempo de detección** | Métrica caída → alerta. Depende del observador y su propagación, no de este servicio. | Objetivo < 1 minuto (pendiente en el issue de plataforma). |
