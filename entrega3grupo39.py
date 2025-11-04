from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import uuid
import heapq


# ===== MENSAJE =====
class Mensaje:
    def __init__(self, remitente: str, destinatario: str, asunto: str, cuerpo: str, prioridad: str = "Media"):
        if not destinatario:
            raise ValueError("El mensaje debe tener destinatario.")
        self.id = str(uuid.uuid4())
        self.remitente = remitente
        self.destinatario = destinatario
        self.asunto = asunto
        self.cuerpo = cuerpo
        self.fecha = datetime.now()
        self.leido = False
        self.prioridad = prioridad  # Alta | Media | Baja

    def marcar_leido(self) -> None:
        self.leido = True

    def marcar_no_leido(self) -> None:
        self.leido = False

    def __repr__(self) -> str:
        marca = "✓" if self.leido else "•"
        return f"<{marca} {self.asunto} ({self.prioridad})>"


# ===== CARPETA (ÁRBOL) =====
class Carpeta:
    """Nodo del árbol: contiene mensajes y subcarpetas."""
    def __init__(self, nombre: str, padre: Optional["Carpeta"] = None):
        self.nombre = nombre
        self._mensajes: List[Mensaje] = []
        self._subcarpetas: Dict[str, "Carpeta"] = {}
        self._padre = padre

    @property
    def subcarpetas(self) -> Dict[str, "Carpeta"]:
        return self._subcarpetas

    @property
    def padre(self) -> Optional["Carpeta"]:
        return self._padre

    # Mensajes
    def agregar_mensaje(self, mensaje: Mensaje) -> None:
        self._mensajes.append(mensaje)

    def quitar_mensaje(self, mensaje: Mensaje) -> None:
        self._mensajes.remove(mensaje)

    def mensajes(self) -> List[Mensaje]:
        return list(self._mensajes)

    def obtener_por_indice(self, idx: int) -> Optional[Mensaje]:
        return self._mensajes[idx] if 0 <= idx < len(self._mensajes) else None

    # Subcarpetas
    def agregar_subcarpeta(self, carpeta: "Carpeta") -> None:
        if carpeta.nombre in self._subcarpetas:
            raise ValueError(f"La subcarpeta '{carpeta.nombre}' ya existe.")
        carpeta._padre = self
        self._subcarpetas[carpeta.nombre] = carpeta

    def crear_subcarpeta(self, nombre: str) -> "Carpeta":
        if nombre in self._subcarpetas:
            raise ValueError(f"La subcarpeta '{nombre}' ya existe.")
        nueva = Carpeta(nombre, padre=self)
        self._subcarpetas[nombre] = nueva
        return nueva

    def obtener_subcarpeta(self, nombre: str) -> Optional["Carpeta"]:
        return self._subcarpetas.get(nombre)

    # Utilitario (para pruebas/menú)
    def listar_mensajes(self, con_indices: bool = False) -> None:
        msgs = self.mensajes()
        if not msgs:
            print("No hay mensajes.")
            return
        for i, m in enumerate(msgs, 1):
            marca = "✓" if m.leido else "•"
            pref = f"{i}. " if con_indices else ""
            print(f"{pref}{marca} {m.fecha:%Y-%m-%d %H:%M} | {m.remitente}->{m.destinatario} | {m.asunto} | {m.prioridad}")


# ===== SISTEMA CORREO (OPERACIONES SOBRE EL ÁRBOL) =====
class SistemaCorreo:
    """
    Complejidad:
      - mover_mensaje:  Tiempo O(N + C + m) | Espacio O(D)
      - buscar_mensajes_recursivo: Tiempo O(N + C) | Espacio O(N + D)
        N=mensajes totales, C=carpetas, D=profundidad del árbol, m=mensajes en carpeta origen.
    """
    def __init__(self, carpeta_raiz: Carpeta):
        self.carpeta_raiz = carpeta_raiz

    def _find_message_in_tree(self, carpeta: Carpeta, mensaje: Mensaje) -> Optional[Carpeta]:
        for m in carpeta.mensajes():
            if m.id == mensaje.id:
                return carpeta
        for sub in carpeta.subcarpetas.values():
            hallada = self._find_message_in_tree(sub, mensaje)
            if hallada:
                return hallada
        return None

    def mover_mensaje(self, mensaje: Mensaje, carpeta_destino: Carpeta) -> None:
        origen = self._find_message_in_tree(self.carpeta_raiz, mensaje)
        if not origen:
            raise ValueError("Mensaje no encontrado en el árbol.")
        origen.quitar_mensaje(mensaje)
        carpeta_destino.agregar_mensaje(mensaje)

    def buscar_mensajes_recursivo(
        self, criterio: str, valor: str, carpeta_actual: Optional[Carpeta] = None
    ) -> List[Mensaje]:
        if carpeta_actual is None:
            carpeta_actual = self.carpeta_raiz
        v = valor.lower()
        res: List[Mensaje] = []
        for m in carpeta_actual.mensajes():
            if criterio == "asunto" and v in m.asunto.lower():
                res.append(m)
            elif criterio == "remitente" and v in m.remitente.lower():
                res.append(m)
        for sub in carpeta_actual.subcarpetas.values():
            res.extend(self.buscar_mensajes_recursivo(criterio, valor, sub))
        return res


# ===== COLA DE PRIORIDADES (EXTRA) =====
class ColaPrioridades:
    prioridad_valor = {"Alta": 1, "Media": 2, "Baja": 3}

    def __init__(self):
        self.cola: List[Tuple[int, Mensaje]] = []

    def agregar(self, mensaje: Mensaje) -> None:
        heapq.heappush(self.cola, (self.prioridad_valor.get(mensaje.prioridad, 2), mensaje))

    def procesar(self) -> Optional[Mensaje]:
        return heapq.heappop(self.cola)[1] if self.cola else None


# ===== USUARIO =====
class Usuario:
    def __init__(self, nombre: str, email: str):
        self.nombre = nombre
        self.email = email
        self._raiz = Carpeta("Root")
        # carpetas base
        self._raiz.crear_subcarpeta("Entrada")
        self._raiz.crear_subcarpeta("Enviados")
        self._raiz.crear_subcarpeta("Prioritarios")

    def raiz(self) -> Carpeta:
        return self._raiz

    def obtener_carpeta_por_ruta(self, ruta: str) -> Carpeta:
        partes = ruta.strip("/").split("/")
        actual = self._raiz
        for p in partes:
            sub = actual.obtener_subcarpeta(p)
            if not sub:
                raise ValueError(f"No existe la carpeta '{p}' en la ruta '{ruta}'")
            actual = sub
        return actual

    def bandeja_entrada(self) -> Carpeta:
        return self._raiz.obtener_subcarpeta("Entrada")

    def carpeta_enviados(self) -> Carpeta:
        return self._raiz.obtener_subcarpeta("Enviados")

    def redactar(self, destinatario: str, asunto: str, cuerpo: str, prioridad: str = "Media") -> Mensaje:
        return Mensaje(self.email, destinatario, asunto, cuerpo, prioridad)

    def enviar_mensaje(self, servidor: "IMensajeria", destinatario: str, asunto: str, cuerpo: str, prioridad="Media") -> None:
        servidor.enviar(self.redactar(destinatario, asunto, cuerpo, prioridad))


# ===== INTERFAZ / SERVIDOR =====
class IMensajeria(ABC):
    @abstractmethod
    def enviar(self, m: Mensaje) -> None:
        ...


class ServidorCorreo(IMensajeria):
    def __init__(self):
        self.usuarios: Dict[str, Usuario] = {}
        # filtro simple por palabra clave → carpeta destino (se crea si no existe)
        self.filtros = {"urgente": "Prioritarios", "oferta": "Promociones", "universidad": "Académicos"}
        self.cola = ColaPrioridades()

    def registrar_usuario(self, usuario: Usuario) -> None:
        if usuario.email in self.usuarios:
            raise ValueError(f"El email {usuario.email} ya está registrado.")
        self.usuarios[usuario.email] = usuario

    def _get_usuario(self, email: str) -> Usuario:
        u = self.usuarios.get(email)
        if not u:
            raise ValueError(f"No existe el usuario {email}")
        return u

    def _asegurar_carpeta_en_raiz(self, usuario: Usuario, nombre: str) -> Carpeta:
        raiz = usuario.raiz()
        if nombre not in raiz.subcarpetas:
            raiz.crear_subcarpeta(nombre)
        return raiz.subcarpetas[nombre]

    def aplicar_filtros(self, mensaje: Mensaje, usuario: Usuario) -> None:
        destino = usuario.bandeja_entrada()
        for palabra, carpeta in self.filtros.items():
            if palabra in mensaje.asunto.lower() or palabra in mensaje.cuerpo.lower():
                destino = self._asegurar_carpeta_en_raiz(usuario, carpeta)
                break
        destino.agregar_mensaje(mensaje)

    def enviar(self, m: Mensaje) -> None:
        # Enviados del remitente (si está registrado)
        try:
            remitente = self._get_usuario(m.remitente)
            remitente.carpeta_enviados().agregar_mensaje(m)
        except ValueError:
            pass
        # Entrega al destinatario con cola y filtros
        try:
            destinatario = self._get_usuario(m.destinatario)
            self.cola.agregar(m)
            _ = self.cola.procesar()  # se procesa de inmediato para este modelo
            self.aplicar_filtros(m, destinatario)
        except ValueError:
            pass


# ===== RED DE SERVIDORES (EXTRA) =====
class RedServidores:
    def __init__(self):
        self.conexiones: Dict[str, List[str]] = {}

    def conectar(self, a: str, b: str) -> None:
        self.conexiones.setdefault(a, []).append(b)
        self.conexiones.setdefault(b, []).append(a)

    def bfs(self, inicio: str) -> List[str]:
        visitados: List[str] = []
        cola: List[str] = [inicio]
        while cola:
            actual = cola.pop(0)
            if actual not in visitados:
                visitados.append(actual)
                cola.extend(self.conexiones.get(actual, []))
        return visitados

    def dfs(self, inicio: str, visitados: Optional[List[str]] = None) -> List[str]:
        if visitados is None:
            visitados = []
        visitados.append(inicio)
        for vecino in self.conexiones.get(inicio, []):
            if vecino not in visitados:
                self.dfs(vecino, visitados)
        return visitados
