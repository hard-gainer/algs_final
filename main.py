import heapq


def dijkstra(graph, start, end, criterion):
    """Находит кратчайший путь в графе по заданному критерию.
    
    Args:
        graph: Граф в виде списка смежности
        start: Начальная вершина
        end: Конечная вершина
        criterion: Критерий оптимизации ('L' - длина, 'T' - время, 'V' - стоимость)
    
    Returns:
        Список вершин пути от start до end или None, если путь не существует
    """
    idx = {"L": 0, "T": 1, "V": 2}[criterion]

    pq = [(0, start, [])]
    visited = {}

    while pq:
        cost, node, path = heapq.heappop(pq)

        if node in visited:
            continue
        visited[node] = cost

        path = path + [node]

        if node == end:
            return path

        for neigh, params in graph[node]:
            if neigh not in visited:
                heapq.heappush(
                    pq,
                    (cost + params[idx], neigh, path)
                )
    return None


def path_metrics(path, graph):
    """Вычисляет суммарные метрики пути: длину, время и стоимость.
    
    Args:
        path: Список вершин, представляющих путь
        graph: Граф в виде списка смежности
    
    Returns:
        Кортеж (length, time, value) - суммарные значения метрик
    """
    l = t = v = 0
    
    for i in range(len(path) - 1):
        for neigh, params in graph[path[i]]:
            if neigh == path[i + 1]:
                l += params[0]
                t += params[1]
                v += params[2]
                break
    return l, t, v


def parse_input(filename):
    """Парсит входной файл с данными о городах, дорогах и запросах.
    
    Args:
        filename: Путь к входному файлу
    
    Returns:
        Кортеж (cities, graph, name_to_id, requests):
        - cities: {id: название города}
        - graph: {id: [(id соседа, (длина, время, стоимость))]}
        - name_to_id: {название города: id}
        - requests: [(старт, финиш, [приоритеты])]
    """
    with open(filename, encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    cities = {}
    graph = {}
    requests = []

    section = None

    # Парсим файл с входными данными
    for line in lines:
        if line.startswith("["):
            section = line
            continue

        if section == "[CITIES]":
            cid, name = line.split(":", 1)
            cities[int(cid)] = name.strip()

        elif section == "[ROADS]":
            road_part, params_part = line.split(":")
            
            city1_str, city2_str = road_part.split("-")
            city1 = int(city1_str.strip())
            city2 = int(city2_str.strip())

            param_values = params_part.split(",")
            length = int(param_values[0].strip())
            time = int(param_values[1].strip())
            cost = int(param_values[2].strip())
            
            graph.setdefault(city1, []).append((city2, (length, time, cost)))
            graph.setdefault(city2, []).append((city1, (length, time, cost)))

        elif section == "[REQUESTS]":
            route_part, priorities_part = line.split("|")
            
            start, end = route_part.split("->")
            start = start.strip()
            end = end.strip()
            
            priorities = []
            for char in priorities_part:
                if char in "ДВС":
                    priorities.append(char)
            
            requests.append((start, end, priorities))

    name_to_id = {v: k for k, v in cities.items()}
    return cities, graph, name_to_id, requests


def solve():
    """Основная функция решения задачи оптимизации маршрутов."""
    # Читаем входные данные
    cities, graph, name_to_id, requests = parse_input("test_cases/test1_no_path.txt")

    with open("output.txt", "w", encoding="utf-8") as out:
        for start_name, end_name, priorities in requests:
            start = name_to_id[start_name]
            end = name_to_id[end_name]

            routes = {}
            # Находим оптимальные маршруты по каждому критерию
            for crit, label in zip(["L", "T", "V"], ["ДЛИНА", "ВРЕМЯ", "СТОИМОСТЬ"]):
                path = dijkstra(graph, start, end, crit)
                
                if path is None:
                    out.write(f"{label}: Путь не найден\n")
                    continue
                
                l, t, v = path_metrics(path, graph)
                routes[label] = (path, (l, t, v))

                out.write(
                    f"{label}: "
                    + " -> ".join(cities[x] for x in path)
                    + f" | Д={l}, В={t}, С={v}\n"
                )

            # Проверяем, были ли найдены какие-либо маршруты
            if not routes:
                out.write("КОМПРОМИСС: Путь не найден (нет связи между городами)\n\n")
                continue

            # Все найденные маршруты
            candidates = list(routes.values())

            # Функция сортировки по приоритетам
            def key_func(item):
                l, t, v = item[1]
                mp = {"Д": l, "В": t, "С": v}
                return tuple(mp[p] for p in priorities)

            # Выбираем лучший маршрут согласно приоритетам
            best_path, (l, t, v) = min(candidates, key=key_func)

            # Выводим компромиссный маршрут
            out.write(
                "КОМПРОМИСС: "
                + " -> ".join(cities[x] for x in best_path)
                + f" | Д={l}, В={t}, С={v}\n\n"
            )


if __name__ == "__main__":
    solve()
