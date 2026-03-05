import heapq

# --- Ciudades con servicio de carruaje ---
CARRIAGE_CITIES = {"Carrera Blanca", "Soledad", "Riften", "Markarth", "Ventalia"}

# --- Rutas caminando (tiempo en horas) ---
walking_routes = {
    ("Carrera Blanca", "Morthal"): 24.25,
    ("Carrera Blanca", "Soledad"): 23.5,
    ("Carrera Blanca", "Riften"): 25,
    ("Carrera Blanca", "Markarth"): 19,
    ("Carrera Blanca", "Lucero del Alba"): 15,
    ("Carrera Blanca", "Hibernalia"): 18.75,
    ("Carrera Blanca", "Ventalia"): 15.5,
    ("Carrera Blanca", "Falkreath"): 14,

    ("Soledad", "Morthal"): 10,
    ("Soledad", "Markarth"): 19.5,
    ("Soledad", "Falkreath"): 13.25,

    ("Markarth", "Morthal"): 23,
    ("Markarth", "Falkreath"): 16,

    ("Morthal", "Lucero del Alba"): 6.5,
    ("Morthal", "Hibernalia"): 24,
    ("Morthal", "Ventalia"): 20.75,
    ("Morthal", "Falkreath"): 23.25,

    ("Lucero del Alba", "Hibernalia"): 15.75,
    ("Lucero del Alba", "Ventalia"): 14.75,

    ("Hibernalia", "Ventalia"): 11,

    ("Ventalia", "Riften"): 10.5,

    ("Riften", "Falkreath"): 20
}

# --- Rutas en carruaje (tiempo en horas) ---
carriage_routes = {
    ("Carrera Blanca", "Morthal"): 7.75,
    ("Carrera Blanca", "Soledad"): 7.5,
    ("Carrera Blanca", "Riften"): 8,
    ("Carrera Blanca", "Markarth"): 6,
    ("Carrera Blanca", "Lucero del Alba"): 5,
    ("Carrera Blanca", "Hibernalia"): 6,
    ("Carrera Blanca", "Ventalia"): 5,
    ("Carrera Blanca", "Falkreath"): 4.5,
    
    ("Soledad", "Morthal"): 3.25,
    ("Soledad", "Markarth"): 6.25,
    ("Soledad", "Falkreath"): 12,
    ("Soledad", "Lucero del Alba"): 6,
    ("Soledad", "Riften"): 14,
    ("Soledad", "Hibernalia"): 11,
    ("Soledad", "Ventalia"): 10.5,

    ("Markarth", "Morthal"): 7.5,
    ("Markarth", "Falkreath"): 5.25,
    ("Markarth", "Lucero del Alba"): 9.5,
    ("Markarth", "Hibernalia"): 15.25,
    ("Markarth", "Riften"): 12.25,
    ("Markarth", "Ventalia"): 11,
    
    ("Riften", "Morthal"): 16.5,
    ("Riften", "Hibernalia"): 7.5,
    ("Riften", "Lucero del Alba"): 9.25,
    ("Riften", "Ventalia"): 3.5,
    ("Riften", "Falkreath"): 6.5,
    
    ("Ventalia", "Falkreath"): 9.25,
    ("Ventalia", "Morthal"): 6.75,
    ("Ventalia", "Hibernalia"): 3.5,
    ("Ventalia", "Lucero del Alba"): 4.75
}

# --- Función para calcular costo en oro del carruaje ---
def carriage_cost(start, end):
    if start in CARRIAGE_CITIES:
        if end in CARRIAGE_CITIES:
            return 20
        else:
            return 50
    return None

# --- Construcción del grafo ---
def build_graph(use_carriage=True, gold=200):
    graph = {}
    for (a, b), horas in walking_routes.items():
        graph.setdefault(a, []).append((b, horas, 0, "caminando"))
        graph.setdefault(b, []).append((a, horas, 0, "caminando"))
    if use_carriage:
        for (a, b), horas in carriage_routes.items():
            cost = carriage_cost(a, b)
            if cost is not None and cost <= gold:
                graph.setdefault(a, []).append((b, horas, cost, "carruaje"))
                if b in CARRIAGE_CITIES:
                    graph.setdefault(b, []).append((a, horas, cost, "carruaje"))
    return graph

# --- Algoritmo de Dijkstra ---
def dijkstra(graph, start, end, gold=200, mode="time", alpha=0.5):
    # La cola de prioridad guarda:
    # (prioridad, tiempo acumulado, oro gastado, ciudad actual, ruta recorrida)
    pq = [(0, 0, 0, start, [])]
    visited = set()

    while pq:
        priority, time, spent, city, path = heapq.heappop(pq)

        # Si llegamos al destino, devolvemos el resultado
        if city == end:
            return time, spent, path + [(city, 0, 0, None)]

        # Evitamos visitar la misma ciudad con el mismo oro gastado
        if (city, spent) in visited:
            continue
        visited.add((city, spent))

        # Revisamos vecinos (ciudades conectadas)
        for neighbor, horas, cost, modo in graph.get(city, []):
            if spent + cost <= gold:
                new_time = time + horas
                new_spent = spent + cost

                # --- Aquí está lo confuso ---
                # La "prioridad" depende del modo elegido:
                # - "time": solo importa el tiempo total
                # - "gold": solo importa el oro gastado
                # - "balance": se combina tiempo + alpha * oro
                #   (ejemplo: alpha=0.5 → cada septim equivale a 0.5 horas)
                if mode == "time":
                    priority = new_time
                elif mode == "gold":
                    priority = new_spent
                elif mode == "balance":
                    priority = new_time + alpha * new_spent
                else:
                    raise ValueError("Modo inválido")

                # Guardamos el nuevo estado en la cola
                heapq.heappush(
                    pq,
                    (priority, new_time, new_spent, neighbor,
                     path + [(city, horas, cost, modo)])
                )
    return None


# --- Función para imprimir rutas ---
def print_route(result, mode):
    if result is None:
        print(f"[{mode.upper()}] No hay ruta posible. Verifique el nombre de las ciudades.\n")
        return
    time, spent, path = result

    # Encabezado claro para que el usuario entienda qué criterio se usó
    print(f"=== Ruta optimizada por {mode} ===")
    print(f"Tiempo total: {time:.2f} horas")
    print(f"Oro a gastar: {spent} septims\n")
    print("Ruta:")

    # Detalle tramo por tramo
    for i in range(len(path) - 1):
        city, horas, cost, modo = path[i]
        next_city = path[i + 1][0]
        print(f" -> {city} → {next_city} ({horas:.2f}h, {cost} oro, {modo})")

    print(f" -> {path[-1][0]} (destino)")
    print("---------------------------------\n")


# --- Interfaz principal ---
def main():
    print("=== Planificador de rutas en Skyrim ===")
    start = input("Ingresa la ciudad de inicio: ").strip()
    end = input("Ingresa la ciudad destino: ").strip()
    gold = int(input("Ingresa el oro disponible: ").strip())
    print("---------------------------------\n")
    graph = build_graph(use_carriage=True, gold=gold)
    print_route(dijkstra(graph, start, end, gold=gold, mode="time"), "tiempo")
    print_route(dijkstra(graph, start, end, gold=gold, mode="gold"), "oro")
    print_route(dijkstra(graph, start, end, gold=gold, mode="balance", alpha=0.5), "balance")

if __name__ == "__main__":
    main()
