# Sistema de Correo – Entrega 2

Implementación de un sistema de correo con **árbol de carpetas** (estructura recursiva), operaciones de **mover** y **búsqueda recursiva** de mensajes, y envío a través de un **servidor** con filtros simples y **cola de prioridades**.

## Contenidos principales

- `Mensaje`: entidad con id, remitente, destinatario, asunto, cuerpo, fecha, leído y prioridad.
- `Carpeta`: **nodo de árbol** con mensajes, subcarpetas y referencia a su padre.
- `SistemaCorreo`: operaciones sobre el árbol:
  - `_find_message_in_tree(carpeta, mensaje)`
  - `mover_mensaje(mensaje, carpeta_destino)`
  - `buscar_mensajes_recursivo(criterio, valor, carpeta_actual=None)`
- `Usuario`: raíz de carpetas (`Root`) con **Entrada**, **Enviados** y **Prioritarios**; navegación por **rutas**.
- `IMensajeria / ServidorCorreo`: interfaz y servidor con **filtros por palabra clave** y **cola de prioridades** (`heapq`).
- `RedServidores` (extra): grafo con BFS/DFS.

## Cómo correr (prueba rápida)

1. Guardar el archivo principal como `entrega3grupo39.py`.
2. En la **misma carpeta**, ejecutar:
   ```bash
   python test_run.py
   ```

## Complejidad (resumen)

- `mover_mensaje` — Tiempo: O(N + C + m) | Espacio: O(D)  
- `buscar_mensajes_recursivo` — Tiempo: O(N + C) | Espacio: O(N + D)

## Diagrama UML (Mermaid)

```mermaid
classDiagram
class IMensajeria {
  <<interface>>
  +enviar(m: Mensaje): None
}

class ServidorCorreo {
  -usuarios: Dict[str, Usuario]
  -filtros: Dict[str, str]
  -cola: ColaPrioridades
  +registrar_usuario(u: Usuario): None
  +enviar(m: Mensaje): None
  +aplicar_filtros(m: Mensaje, u: Usuario): None
}

class Usuario {
  -nombre: str
  -email: str
  -_raiz: Carpeta
  +raiz(): Carpeta
  +obtener_carpeta_por_ruta(ruta: str): Carpeta
  +bandeja_entrada(): Carpeta
  +carpeta_enviados(): Carpeta
  +enviar_mensaje(servidor: IMensajeria, ...): None
}

class SistemaCorreo {
  -carpeta_raiz: Carpeta
  +mover_mensaje(m: Mensaje, carpeta_destino: Carpeta): None
  +buscar_mensajes_recursivo(criterio: str, valor: str, carpeta_actual: Carpeta?): List[Mensaje]
  #_find_message_in_tree(carpeta: Carpeta, m: Mensaje): Carpeta?
}

class Carpeta {
  -nombre: str
  -_mensajes: List[Mensaje]
  -_subcarpetas: Dict[str, Carpeta]
  -_padre: Carpeta?
  +agregar_mensaje(m: Mensaje): None
  +quitar_mensaje(m: Mensaje): None
  +mensajes(): List[Mensaje]
  +crear_subcarpeta(nombre: str): Carpeta
  +obtener_subcarpeta(nombre: str): Carpeta?
}

class Mensaje {
  -id: str
  -remitente: str
  -destinatario: str
  -asunto: str
  -cuerpo: str
  -fecha: datetime
  -leido: bool
  -prioridad: str
  +marcar_leido(): None
  +marcar_no_leido(): None
}

class ColaPrioridades {
  -cola: List[(int, Mensaje)]
  +agregar(m: Mensaje): None
  +procesar(): Mensaje?
}

class RedServidores {
  -conexiones: Dict[str, List[str]]
  +conectar(a: str, b: str): None
  +bfs(inicio: str): List[str]
  +dfs(inicio: str): List[str]
}

IMensajeria <|.. ServidorCorreo
ServidorCorreo --> Usuario : registra/entrega
Usuario *-- Carpeta : raíz
SistemaCorreo --> Carpeta : opera
Carpeta --> Mensaje : contiene
ServidorCorreo --> ColaPrioridades : prioriza
```

