from entrega3grupo39 import Usuario, ServidorCorreo, SistemaCorreo

def imprimir_carpeta(carpeta):
    msgs = carpeta.mensajes()
    if not msgs:
        print("(vacía)")
    else:
        for i, m in enumerate(msgs, 1):
            marca = "✓" if m.leido else "•"
            print(f"{i}. {marca} {m.fecha:%Y-%m-%d %H:%M} | {m.remitente}->{m.destinatario} | {m.asunto} | {m.prioridad}")

# Setup
srv = ServidorCorreo()
u1 = Usuario("Luis", "luis@mail.com")
u2 = Usuario("Ana", "ana@mail.com")
srv.registrar_usuario(u1)
srv.registrar_usuario(u2)
sysc = SistemaCorreo(u2.raiz())

# Envíos
u1.enviar_mensaje(srv, "ana@mail.com", "Reunión", "Nos vemos mañana", "Media")
u1.enviar_mensaje(srv, "ana@mail.com", "Mensaje urgente", "Necesito respuesta urgente", "Alta")

print("\n--- Entrada de Ana ---")
imprimir_carpeta(u2.bandeja_entrada())

print("\n--- Prioritarios de Ana ---")
imprimir_carpeta(u2.raiz().obtener_subcarpeta("Prioritarios"))

# Movimiento de mensajes
if u2.bandeja_entrada().mensajes():
    arch = u2.raiz().crear_subcarpeta("Archivados")
    msg = u2.bandeja_entrada().obtener_por_indice(0)
    sysc.mover_mensaje(msg, arch)

print("\n--- Después de mover (Entrada / Archivados) ---")
imprimir_carpeta(u2.bandeja_entrada())
imprimir_carpeta(u2.raiz().obtener_subcarpeta("Archivados"))

print("\n--- Búsqueda recursiva: asunto='reunión' ---")
for m in sysc.buscar_mensajes_recursivo("asunto", "reunión"):
    print("  ->", m.asunto, "de", m.remitente)
