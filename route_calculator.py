import heapq
import math
from collections import OrderedDict
import osmnx as ox


class RouteCalculator:
    """
    Класс для расчета оптимальных маршрутов на графе дорожной сети.

    Использует библиотеку OSMnx для работы с геоданными и алгоритм A* для поиска путей.
    Поддерживает кэширование геокодирования и рассчитанных маршрутов (LRU-кэш).

    Attributes:
        graph (networkx.MultiDiGraph): Граф дорожной сети OpenStreetMap.
        weight (str): Атрибут ребра, используемый как вес (напр., 'length' или 'travel_time').
        route_cache (OrderedDict): Кэш последних рассчитанных маршрутов.
        cache_size (int): Максимальное количество записей в кэше маршрутов.
        geocode_cache (dict): Кэш результатов геокодирования адресов.
    """

    def __init__(self, graph, weight='length'):
        """
        Инициализирует калькулятор маршрутов.

        Args:
            graph (networkx.MultiDiGraph): Загруженный граф дорожной сети.
            weight (str, optional): Вес ребер для оптимизации. По умолчанию 'length'.
        """
        self.graph = graph
        self.weight = weight
        self.route_cache = OrderedDict()
        self.cache_size = 1024
        self.geocode_cache = {}

    def calculate_route(self, start_address, end_address, use_cache=True):
        """
        Рассчитывает маршрут между двумя текстовыми адресами или координатами.

        Args:
            start_address (str): Адрес отправления или координаты в формате "lat, lon".
            end_address (str): Адрес назначения или координаты в формате "lat, lon".
            use_cache (bool, optional): Использовать ли кэширование маршрутов. По умолчанию True.

        Returns:
            tuple: (route_coords, route_length_km, orig_point, dest_point)
                - route_coords (list): Список кортежей (lat, lon) всех точек пути.
                - route_length_km (float): Полная длина пути в километрах.
                - orig_point (tuple): Координаты (lat, lon) точки старта.
                - dest_point (tuple): Координаты (lat, lon) точки финиша.

        Raises:
            Exception: Если адрес не найден или маршрут невозможно построить.
        """
        try:
            # Проверяем, является ли ввод координатами
            orig = self._parse_input(start_address)
            dest = self._parse_input(end_address)

            orig_node = ox.nearest_nodes(self.graph, orig[1], orig[0])
            dest_node = ox.nearest_nodes(self.graph, dest[1], dest[0])

            if use_cache:
                route = self._shortest_path_cached(orig_node, dest_node)
            else:
                route = self._shortest_path_astar(orig_node, dest_node)

            if not route:
                raise Exception("Маршрут не найден (возможно, узлы не связаны)")

            route_coords, route_length = self._extract_route_info(route)
            route_length_km = route_length / 1000

            return route_coords, route_length_km, orig, dest

        except Exception as e:
            raise Exception(f"Ошибка расчета маршрута: {e}")

    def _parse_input(self, input_str):
        """
        Парсит входную строку, определяя, является ли она координатами или адресом.

        Args:
            input_str (str): Входная строка (адрес или координаты).

        Returns:
            tuple: Координаты (latitude, longitude).
        """
        # Пробуем распарсить как координаты
        try:
            # Удаляем лишние пробелы и разделяем по запятой
            parts = input_str.strip().split(',')
            if len(parts) == 2:
                lat = float(parts[0].strip())
                lon = float(parts[1].strip())
                # Проверяем, что координаты в допустимом диапазоне
                if -90 <= lat <= 90 and -180 <= lon <= 180:
                    return (lat, lon)
        except (ValueError, AttributeError):
            pass

        # Если не удалось распарсить как координаты, считаем адресом
        return self._geocode_cached(input_str)

    def _geocode_cached(self, address):
        """
        Геокодирует адрес в координаты (lat, lon) с использованием внутреннего кэша.

        Args:
            address (str): Текстовый адрес.

        Returns:
            tuple: Координаты (latitude, longitude).

        Raises:
            Exception: Если OpenStreetMap не может найти указанный адрес.
        """
        if address in self.geocode_cache:
            return self.geocode_cache[address]

        try:
            location = ox.geocode(address)
            self.geocode_cache[address] = location
            return location
        except Exception:
            raise Exception(f"Не удалось найти адрес: {address}")

    def _shortest_path_cached(self, orig_node, dest_node):
        """
        Ищет кратчайший путь, используя механизм кэширования (LRU).

        Для неориентированных графов автоматически сохраняет обратный путь.

        Args:
            orig_node (int): ID начального узла графа.
            dest_node (int): ID целевого узла графа.

        Returns:
            list: Список ID узлов, составляющих путь, или None.
        """
        cache_key = (orig_node, dest_node)

        if cache_key in self.route_cache:
            self.route_cache.move_to_end(cache_key)
            return self.route_cache[cache_key]

        path = self._shortest_path_astar(orig_node, dest_node)

        if path:
            self.route_cache[cache_key] = path
            if not self.graph.is_directed():
                reverse_key = (dest_node, orig_node)
                if reverse_key not in self.route_cache:
                    self.route_cache[reverse_key] = path[::-1]

            while len(self.route_cache) > self.cache_size:
                self.route_cache.popitem(last=False)

        return path

    def _haversine_distance(self, node1, node2):
        """
        Вычисляет расстояние (эвристику) между двумя узлами по формуле гаверсинуса.

        Используется в качестве допустимой эвристической функции для A*.

        Args:
            node1 (int): ID первого узла.
            node2 (int): ID второго узла.

        Returns:
            float: Расстояние между узлами в метрах.
        """
        node1_data = self.graph.nodes[node1]
        node2_data = self.graph.nodes[node2]

        lat1, lon1 = math.radians(node1_data['y']), math.radians(node1_data['x'])
        lat2, lon2 = math.radians(node2_data['y']), math.radians(node2_data['x'])

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))
        return 6371000 * c

    def _shortest_path_astar(self, orig_node, dest_node):
        """
        Реализация алгоритма A* для поиска кратчайшего пути.

        Args:
            orig_node (int): ID начального узла.
            dest_node (int): ID целевого узла.

        Returns:
            list: Оптимальный список ID узлов (путь) или None, если путь не найден.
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

        g_scores = {orig_node: 0}
        f_scores = {orig_node: get_heuristic(orig_node)}
        previous_nodes = {}
        visited = set()
        priority_queue = [(f_scores[orig_node], g_scores[orig_node], orig_node)]

        while priority_queue:
            current_f_score, current_g_score, current_node = heapq.heappop(priority_queue)

            if current_node == dest_node:
                break
            if current_node in visited:
                continue

            visited.add(current_node)
            edges_data = self.graph[current_node]

            for neighbor, edge_dict in edges_data.items():
                if neighbor in visited:
                    continue

                min_edge_weight = float('inf')
                for edge_attrs in edge_dict.values():
                    w = edge_attrs.get(self.weight, edge_attrs.get('length', 1))
                    if w < min_edge_weight:
                        min_edge_weight = w

                tentative_g_score = current_g_score + min_edge_weight

                if tentative_g_score < g_scores.get(neighbor, float('inf')):
                    previous_nodes[neighbor] = current_node
                    g_scores[neighbor] = tentative_g_score
                    f_score = tentative_g_score + get_heuristic(neighbor)
                    f_scores[neighbor] = f_score
                    heapq.heappush(priority_queue, (f_score, tentative_g_score, neighbor))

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
        """
        Преобразует последовательность узлов в координаты и рассчитывает общую длину.

        Args:
            route (list): Список ID узлов пути.

        Returns:
            tuple: (route_coords, route_length)
                - route_coords (list): Список (lat, lon).
                - route_length (float): Суммарная длина в метрах.
        """
        route_coords = []
        route_length = 0

        for i in range(len(route) - 1):
            u, v = route[i], route[i + 1]
            edge_data = self.graph.get_edge_data(u, v)

            if edge_data:
                best_edge = min(edge_data.values(), key=lambda x: x.get(self.weight, float('inf')))
                route_length += best_edge.get('length', 0)
                node_data = self.graph.nodes[u]
                route_coords.append((node_data['y'], node_data['x']))

        if route:
            last_node = self.graph.nodes[route[-1]]
            route_coords.append((last_node['y'], last_node['x']))

        return route_coords, route_length

    @staticmethod
    def calculate_route_info(route_length_km, transport_type):
        """
        Рассчитывает потребительскую информацию (калории, топливо) на основе длины пути.

        Args:
            route_length_km (float): Длина пути в километрах.
            transport_type (str): Тип транспорта ("Пешеход", "Велосипед" или "Машина").

        Returns:
            str: Форматированная строка с информацией о длине и затратах ресурсов.
        """
        if transport_type == "Пешеход":
            calories = route_length_km * 55
            return f"Длина: {route_length_km:.2f} км. Калории: ~{calories:.0f} ккал"
        elif transport_type == "Велосипед":
            calories = route_length_km * 30
            return f"Длина: {route_length_km:.2f} км. Калории: ~{calories:.0f} ккал"
        else:
            avg_consumption = 10
            fuel = (route_length_km * avg_consumption) / 100
            return f"Длина: {route_length_km:.2f} км. Расход топлива: ~{fuel:.2f} л"

    def clear_cache(self):
        """Полностью очищает кэш маршрутов и геокодирования."""
        self.route_cache.clear()
        self.geocode_cache.clear()

    def get_cache_info(self):
        """
        Возвращает статистику использования кэша.

        Returns:
            dict: Состояние заполненности кэшей.
        """
        return {
            'route_cache': {
                'size': len(self.route_cache),
                'max_size': self.cache_size
            },
            'geocode_cache': {
                'size': len(self.geocode_cache)
            }
        }

