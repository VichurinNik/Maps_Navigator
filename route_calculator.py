import heapq
import osmnx as ox
import math
from collections import OrderedDict


class RouteCalculator:
    def __init__(self, graph, weight='length'):

        self.graph = graph
        self.weight = weight
        self.route_cache = OrderedDict()
        self.cache_size = 1024
        self.geocode_cache = {}

    def calculate_route(self, start_address, end_address, use_cache=True):
        try:
            # Геокодирование адресов
            orig = self._geocode_cached(start_address)
            dest = self._geocode_cached(end_address)

            # Находим ближайшие узлы
            # ox.geocode возвращает (lat, lon), а nearest_nodes принимает (X, Y) -> (lon, lat)
            orig_node = ox.nearest_nodes(self.graph, orig[1], orig[0])
            dest_node = ox.nearest_nodes(self.graph, dest[1], dest[0])

            # Строим маршрут
            if use_cache:
                route = self._shortest_path_cached(orig_node, dest_node)
            else:
                route = self._shortest_path_astar(orig_node, dest_node)

            if not route:
                raise Exception("Маршрут не найден (возможно, узлы не связаны)")

            # Извлекаем координаты и длину маршрута
            route_coords, route_length = self._extract_route_info(route)

            # Преобразуем длину из метров в километры
            route_length_km = route_length / 1000

            return route_coords, route_length_km, orig, dest

        except Exception as e:
            # Пробрасываем ошибку выше с понятным описанием
            raise Exception(f"Ошибка расчета маршрута: {e}")

    def _geocode_cached(self, address):
        """Геокодирование с кэшированием и обработкой ошибок"""
        if address in self.geocode_cache:
            return self.geocode_cache[address]

        try:
            location = ox.geocode(address)
            self.geocode_cache[address] = location
            return location
        except Exception:
            raise Exception(f"Не удалось найти адрес: {address}")

    def _shortest_path_cached(self, orig_node, dest_node):
        """Поиск пути с кэшированием (LRU)"""
        cache_key = (orig_node, dest_node)

        if cache_key in self.route_cache:
            # Перемещаем использованный элемент в конец (обновляем "свежесть" для LRU)
            self.route_cache.move_to_end(cache_key)
            return self.route_cache[cache_key]

        path = self._shortest_path_astar(orig_node, dest_node)

        if path:
            self.route_cache[cache_key] = path

            # Для неориентированных графов кэшируем обратный путь
            if not self.graph.is_directed():
                reverse_key = (dest_node, orig_node)
                if reverse_key not in self.route_cache:
                    self.route_cache[reverse_key] = path[::-1]

            # Управление размером кэша (удаляем самый старый элемент)
            while len(self.route_cache) > self.cache_size:
                self.route_cache.popitem(last=False)

        return path

    def _haversine_distance(self, node1, node2):
        """
        Вычисляет расстояние по формуле гаверсинуса между двумя узлами
        """
        node1_data = self.graph.nodes[node1]
        node2_data = self.graph.nodes[node2]

        lat1, lon1 = math.radians(node1_data['y']), math.radians(node1_data['x'])
        lat2, lon2 = math.radians(node2_data['y']), math.radians(node2_data['x'])

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))

        radius = 6371000  # Радиус Земли в метрах

        return radius * c

    def _shortest_path_astar(self, orig_node, dest_node):
        """
        Алгоритм A* (оптимизированный)
        """
        if orig_node not in self.graph.nodes or dest_node not in self.graph.nodes:
            return None

        heuristic_cache = {}

        def get_heuristic(node):
            if node in heuristic_cache:
                return heuristic_cache[node]
            distance = self._haversine_distance(node, dest_node)
            heuristic_cache[node] = distance
            return distance

        # ИСПРАВЛЕНИЕ: Не инициализируем словари для всего графа сразу.
        # Используем .get() с дефолтными значениями для экономии памяти и времени.
        g_scores = {orig_node: 0}
        f_scores = {orig_node: get_heuristic(orig_node)}

        previous_nodes = {}
        visited = set()

        # Priority Queue: (f_score, g_score, node)
        priority_queue = [(f_scores[orig_node], g_scores[orig_node], orig_node)]

        while priority_queue:
            current_f_score, current_g_score, current_node = heapq.heappop(priority_queue)

            if current_node == dest_node:
                break

            # Если мы уже нашли более короткий путь к этому узлу и обработали его
            if current_node in visited:
                continue

            visited.add(current_node)

            # Получаем соседей
            edges_data = self.graph[current_node]

            for neighbor, edge_dict in edges_data.items():
                if neighbor in visited:
                    continue

                # ИСПРАВЛЕНИЕ: Безопасное получение веса.
                # Находим минимальный вес ребра (в мультиграфе может быть несколько ребер между узлами)
                min_edge_weight = float('inf')
                for edge_attrs in edge_dict.values():
                    # Если атрибута веса нет, используем длину или 1 как fallback
                    w = edge_attrs.get(self.weight, edge_attrs.get('length', 1))
                    if w < min_edge_weight:
                        min_edge_weight = w

                tentative_g_score = current_g_score + min_edge_weight

                # Если путь лучше, чем известный ранее (или если узел встречен впервые)
                if tentative_g_score < g_scores.get(neighbor, float('inf')):
                    previous_nodes[neighbor] = current_node
                    g_scores[neighbor] = tentative_g_score
                    f_score = tentative_g_score + get_heuristic(neighbor)
                    f_scores[neighbor] = f_score

                    heapq.heappush(priority_queue, (f_score, tentative_g_score, neighbor))

        # Восстанавливаем путь
        if dest_node not in previous_nodes and orig_node != dest_node:
            return None

        if orig_node == dest_node:
            return [orig_node]

        path = []
        current = dest_node
        while current != orig_node:
            path.append(current)
            current = previous_nodes[current]
        path.append(orig_node)

        return path[::-1]

    def _extract_route_info(self, route):
        """Извлекает координаты и длину маршрута"""
        route_coords = []
        route_length = 0

        for i in range(len(route) - 1):
            u, v = route[i], route[i + 1]
            # Получаем все ребра между двумя узлами (их может быть несколько)
            edge_data = self.graph.get_edge_data(u, v)

            if edge_data:
                # ИСПРАВЛЕНИЕ: Выбираем ребро с минимальным весом/длиной,
                # чтобы соответствовать логике поиска пути.
                # Ранее бралось просто первое попавшееся ребро list(edge_data.values())[0]
                best_edge = min(edge_data.values(), key=lambda x: x.get(self.weight, float('inf')))

                length = best_edge.get('length', 0)
                route_length += length

                node_data = self.graph.nodes[u]
                route_coords.append((node_data['y'], node_data['x']))

        if route:
            last_node = self.graph.nodes[route[-1]]
            route_coords.append((last_node['y'], last_node['x']))

        return route_coords, route_length

    @staticmethod
    def calculate_route_info(route_length_km, transport_type):
        """Рассчитывает дополнительную информацию о маршруте"""
        if transport_type == "Пешеход":
            # Примерно 50-60 ккал на км при ходьбе
            calories = route_length_km * 55
            return f"Длина: {route_length_km:.2f} км. Калории: ~{calories:.0f} ккал"
        elif transport_type == "Велосипед":
            # Примерно 25-30 ккал на км
            calories = route_length_km * 30
            return f"Длина: {route_length_km:.2f} км. Калории: ~{calories:.0f} ккал"
        else:  # Машина
            # ИСПРАВЛЕНИЕ: Более реалистичный расчет (средний расход 10л/100км)
            # Формула: (км * расход_на_100) / 100
            avg_consumption = 10  # Литров на 100 км
            fuel = (route_length_km * avg_consumption) / 100
            return f"Длина: {route_length_km:.2f} км. Расход топлива: ~{fuel:.2f} л"

    def clear_cache(self):
        self.route_cache.clear()
        self.geocode_cache.clear()

    def get_cache_info(self):
        return {
            'route_cache': {
                'size': len(self.route_cache),
                'max_size': self.cache_size
            },
            'geocode_cache': {
                'size': len(self.geocode_cache)
            }
        }