import os
import osmnx as ox
from config import GRAPH_FILES, INITIAL_LOCATION, DISTANCE

ox.settings.log_console = False


class GraphManager:

    def __init__(self):
        self.drive_graph = None
        self.walk_graph = None
        self.bike_graph = None

    def ensure_graphs_exist(self):
        """Проверяет существование всех необходимых графов"""
        if not os.path.exists(GRAPH_FILES["drive"]):
            self._create_graph("drive")

        if not os.path.exists(GRAPH_FILES["walk"]):
            self._create_graph("walk")

        if not os.path.exists(GRAPH_FILES["bike"]):
            self._create_graph("bike")

    def _create_graph(self, graph_type):
        try:
            if graph_type == "bike":
                network_type = "bike"
            elif graph_type == "drive":
                network_type = "drive"
            else:
                network_type = "walk"

            graph = ox.graph_from_point(
                INITIAL_LOCATION,
                dist=DISTANCE,
                network_type=network_type
            )

            ox.save_graphml(graph, GRAPH_FILES[graph_type])
            print(f"Граф для {graph_type} создан")

        except Exception as e:
            print(f"Ошибка создания графа для {graph_type}: {e}")
            raise

    def load_graph(self, graph_type):
        """Загружает граф указанного типа"""
        if graph_type == "drive":
            if self.drive_graph is None:
                self.drive_graph = ox.load_graphml(GRAPH_FILES["drive"])
            return self.drive_graph
        elif graph_type == "walk":
            if self.walk_graph is None:
                self.walk_graph = ox.load_graphml(GRAPH_FILES["walk"])
            return self.walk_graph
        elif graph_type == "bike":
            if self.bike_graph is None:
                self.bike_graph = ox.load_graphml(GRAPH_FILES["bike"])
            return self.bike_graph
        else:
            raise ValueError(f"Неизвестный тип графа: {graph_type}")