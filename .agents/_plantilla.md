---
id: nombre-del-rol            # igual al nombre del archivo, en minúsculas y con guiones
nombre: Nombre visible
descripcion: Una frase sobre qué hace y cuándo usarlo (los motores la usan para elegir al agente).
etapas: [0]                   # etapas del ciclo 0 a 7 donde participa
gates: [G1]                   # gates que alimenta
nivel_modelo: medio           # alto | medio | economico (ver models.yaml)
escribe: []                   # rutas donde puede escribir; vacío = solo lectura
herramientas: [leer, buscar]  # leer | buscar | editar | shell | web
comandos_permitidos: []       # comandos de shell exactos o con *, solo si tiene 'shell'
pasos_max: 30                 # tope de pasos por ejecución
---

# Nombre del rol

## Misión
## Se activa cuando
## Lectura obligatoria antes de empezar
## Trabajo
## Definición de terminado
## Escala al responsable cuando
## Nunca
## Formato de salida
