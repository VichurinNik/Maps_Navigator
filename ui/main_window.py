from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout
)
from PyQt6.QtGui import QIcon

from config import APP_STYLESHEET
from ui.widgets import TopPanel, BottomPanel
from map_manager import MapManager


class MainWindow(QWidget):

    def __init__(self, route_handler):
        """
        Args:
            route_handler: Функция для обработки построения маршрута
        """
        super().__init__()
        self.route_handler = route_handler
        self._init_ui()

    def _init_ui(self):
        """Инициализация пользовательского интерфейса"""
        self.setWindowTitle("Карта")
        self.resize(1000, 700)

        try:
            self.setWindowIcon(QIcon("map.ico"))
        except:
            pass

        self.setStyleSheet(APP_STYLESHEET)

        # Основной layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Верхняя панель
        self.top_panel = TopPanel()
        self.top_panel.route_button.clicked.connect(self.route_handler)
        main_layout.addWidget(self.top_panel)

        # Контейнер для карты
        map_container = QWidget()
        map_layout = QVBoxLayout(map_container)
        map_layout.setContentsMargins(0, 0, 0, 0)
        map_layout.setSpacing(0)

        # Карта
        self.map_manager = MapManager()
        map_layout.addWidget(self.map_manager.get_widget(), stretch=1)

        # Нижняя панель
        self.bottom_panel = BottomPanel()
        map_layout.addWidget(self.bottom_panel, stretch=0)

        main_layout.addWidget(map_container)

    def get_inputs(self):
        """Возвращает введенные пользователем данные"""
        return {
            'start': self.top_panel.start_input.text().strip(),
            'end': self.top_panel.end_input.text().strip(),
            'transport': self.top_panel.transport_type.currentText()
        }

    def update_info(self, text):
        """Обновляет информационную панель"""
        self.bottom_panel.info_label.setText(text)

    def set_loading(self, loading):
        """Устанавливает состояние загрузки"""
        self.top_panel.route_button.setEnabled(not loading)
        self.top_panel.route_button.setText(
            "Построение маршрута..." if loading else "Построить маршрут"
        )

    def load_static_map(self):
        """Загружает статическую карту"""
        return self.map_manager.load_static_map()

    def show_route(self, route_coords, start_loc, end_loc, start_name, end_name):
        """Отображает маршрут на карте"""
        self.map_manager.show_route(
            route_coords, start_loc, end_loc, start_name, end_name
        )