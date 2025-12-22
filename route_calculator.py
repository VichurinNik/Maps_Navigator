import heapq
import osmnx as ox
from collections import OrderedDict


class RouteCalculator:
    def __init__(self, graph, weight='length'):
        """
        Инициализация калькулятора маршрутов

        Args:
            graph: Граф дорожной сети
            weight: Атрибут ребра для вычисления веса (по умолчанию 'length')
        """
        self.graph = graph
        self.weight = weight
        self.route_cache = OrderedDict()
        self.cache_size = 1024
        self.geocode_cache = {}

    def calculate_route(self, start_address, end_address, use_cache=True):
        """
        Рассчитывает маршрут между двумя адресами

        Args:
            start_address: Начальный адрес
            end_address: Конечный адрес
            use_cache: Использовать кэш маршрутов

        Returns:
            tuple: (route_coords, route_length_km, orig_coords, dest_coords)
        """
        try:
            # Геокодирование адресов
            orig = self._geocode_cached(start_address)
            dest = self._geocode_cached(end_address)

            # Находим ближайшие узлы
            orig_node = ox.nearest_nodes(self.graph, orig[1], orig[0])
            dest_node = ox.nearest_nodes(self.graph, dest[1], dest[0])

            # Строим маршрут
            if use_cache:
                route = self._shortest_path_cached(orig_node, dest_node)
            else:
                route = self._shortest_path_dijkstra(orig_node, dest_node)

            if not route:
                raise Exception("Маршрут не найден")

            # Извлекаем координаты и длину маршрута
            route_coords, route_length = self._extract_route_info(route)

            # Преобразуем длину из метров в километры
            route_length_km = route_length / 1000

            return route_coords, route_length_km, orig, dest

        except Exception as e:
            raise Exception(f"Ошибка расчета маршрута: {e}")

    def _geocode_cached(self, address):
        """Геокодирование с кэшированием"""
        if address in self.geocode_cache:
            return self.geocode_cache[address]

        location = ox.geocode(address)
        self.geocode_cache[address] = location
        return location

    def _shortest_path_cached(self, orig_node, dest_node):
        """Поиск пути с кэшированием"""
        cache_key = (orig_node, dest_node)

        if cache_key in self.route_cache:
            path = self.route_cache.pop(cache_key)
            self.route_cache[cache_key] = path
            return path

        path = self._shortest_path_dijkstra(orig_node, dest_node)

        # Сохраняем в кэш
        if path:
            self.route_cache[cache_key] = path

            # Для неориентированных графов кэшируем обратный путь
            if not self.graph.is_directed():
                reverse_key = (dest_node, orig_node)
                if reverse_key not in self.route_cache:
                    self.route_cache[reverse_key] = path[::-1]

        # Управление размером кэша
        while len(self.route_cache) > self.cache_size:
            self.route_cache.popitem(last=False)

        return path

    def _shortest_path_dijkstra(self, orig_node, dest_node):
        """Алгоритм Дейкстры без кэширования"""
        if orig_node not in self.graph.nodes or dest_node not in self.graph.nodes:
            return None

        distances = {node: float('inf') for node in self.graph.nodes}
        distances[orig_node] = 0
        previous_nodes = {}
        visited = set()

        priority_queue = [(0, orig_node)]

        while priority_queue:
            current_distance, current_node = heapq.heappop(priority_queue)

            if current_node in visited:
                continue
            visited.add(current_node)

            if current_node == dest_node:
                break

            edges_data = self.graph[current_node]

            for neighbor, edge_dict in edges_data.items():
                if neighbor in visited:
                    continue

                min_edge_weight = float('inf')
                for edge_key, edge_attrs in edge_dict.items():
                    edge_weight = edge_attrs.get(self.weight, 1)
                    if edge_weight < min_edge_weight:
                        min_edge_weight = edge_weight

                new_distance = current_distance + min_edge_weight

                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    previous_nodes[neighbor] = current_node
                    heapq.heappush(priority_queue, (new_distance, neighbor))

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
            edge_data = self.graph.get_edge_data(u, v)

            if edge_data:
                first_edge = list(edge_data.values())[0]
                length = first_edge.get('length', 0)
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
            calories = route_length_km * 60
            return f"Длина маршрута: {route_length_km:.1f} км. Примерно сожжено калорий: {calories:.0f} ккал"
        elif transport_type == "Велосипед":
            calories = route_length_km * 30
            return f"Длина маршрута: {route_length_km:.1f} км. Примерно сожжено калорий: {calories:.0f} ккал"
        else:  # Машина
            fuel = route_length_km * 10 / 100 * 2
            return f"Длина маршрута: {route_length_km:.1f} км. Примерный расход топлива: {fuel:.2f} л"

    def clear_cache(self):
        self.route_cache.clear()
        self.geocode_cache.clear()

    def get_cache_info(self):
        """Возвращает информацию о кэшах"""
        return {
            'route_cache': {
                'size': len(self.route_cache),
                'max_size': self.cache_size
            },
            'geocode_cache': {
                'size': len(self.geocode_cache)
            }
        }