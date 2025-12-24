from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout
)
from PyQt6.QtGui import QIcon

from config import APP_STYLESHEET
from ui.widgets import TopPanel, BottomPanel
from map_manager import MapManager


class MainWindow(QWidget):
    """
    Главное окно приложения для построения маршрутов.

    Служит контейнером для всех UI-компонентов и координирует взаимодействие
    между пользовательским интерфейсом и бизнес-логикой приложения.

    Attributes:
        route_handler (function): Callback-функция для обработки построения маршрутов
        top_panel (TopPanel): Верхняя панель с элементами управления
        bottom_panel (BottomPanel): Нижняя панель с информацией
        map_manager (MapManager): Менеджер для работы с картой
    """

    def __init__(self, route_handler):
        """
        Инициализирует главное окно приложения.

        Args:
            route_handler (function): Функция-обработчик для построения маршрутов,
                                    вызывается при нажатии кнопки "Построить маршрут"
        """
        super().__init__()
        self.route_handler = route_handler
        self._init_ui()

    def _init_ui(self):
        """
        Инициализирует пользовательский интерфейс окна.

        Создает и настраивает все виджеты, устанавливает макеты,
        применяет стили и устанавливает обработчики событий.
        """
        # Основные настройки окна
        self.setWindowTitle("Карта")
        self.resize(1000, 700)

        # Установка иконки приложения (если файл существует)
        try:
            self.setWindowIcon(QIcon("map.ico"))
        except FileNotFoundError:
            # Иконка не является обязательной для работы приложения
            pass

        # Применение стилей CSS
        self.setStyleSheet(APP_STYLESHEET)

        # Основной layout окна
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)  # Убираем отступы по краям

        # Инициализация верхней панели управления
        self.top_panel = TopPanel()
        # Подключаем кнопку построения маршрута к обработчику
        self.top_panel.route_button.clicked.connect(self.route_handler)
        main_layout.addWidget(self.top_panel)

        # Контейнер для карты и нижней панели
        map_container = QWidget()
        map_layout = QVBoxLayout(map_container)
        map_layout.setContentsMargins(0, 0, 0, 0)
        map_layout.setSpacing(0)  # Убираем промежутки между виджетами

        # Инициализация менеджера карты
        self.map_manager = MapManager()
        map_layout.addWidget(self.map_manager.get_widget(), stretch=1)  # Карта занимает всё доступное пространство

        # Инициализация нижней информационной панели
        self.bottom_panel = BottomPanel()
        map_layout.addWidget(self.bottom_panel, stretch=0)  # Панель фиксированной высоты

        # Добавляем контейнер с картой в основной layout
        main_layout.addWidget(map_container)

    def get_inputs(self):
        """
        Получает введенные пользователем данные из интерфейса.

        Returns:
            dict: Словарь с введенными данными:
                - 'start' (str): Начальный адрес
                - 'end' (str): Конечный адрес
                - 'transport' (str): Выбранный тип транспорта
        """
        return {
            'start': self.top_panel.start_input.text().strip(),
            'end': self.top_panel.end_input.text().strip(),
            'transport': self.top_panel.transport_type.currentText()
        }

    def update_info(self, text):
        """
        Обновляет текст в информационной панели.

        Args:
            text (str): Текст для отображения в нижней панели
        """
        self.bottom_panel.info_label.setText(text)

    def set_loading(self, loading):
        """
        Устанавливает состояние загрузки для интерфейса.

        Args:
            loading (bool): Флаг состояния загрузки:
                - True: приложение в процессе загрузки/расчета
                - False: приложение готово к работе
        """
        # Блокируем/разблокируем кнопку построения маршрута
        self.top_panel.route_button.setEnabled(not loading)

        # Меняем текст кнопки в зависимости от состояния
        self.top_panel.route_button.setText(
            "Построение маршрута..." if loading else "Построить маршрут"
        )

    def load_static_map(self):
        """
        Загружает статическую карту в интерфейс.

        Returns:
            bool: True если карта успешно загружена, False в случае ошибки
        """
        return self.map_manager.load_static_map()

    def show_route(self, route_coords, start_loc, end_loc, start_name, end_name):
        """
        Отображает маршрут на карте.

        Args:
            route_coords (list): Список координат маршрута [(lat1, lon1), (lat2, lon2), ...]
            start_loc (tuple): Координаты начальной точки (lat, lon)
            end_loc (tuple): Координаты конечной точки (lat, lon)
            start_name (str): Название начальной точки
            end_name (str): Название конечной точки
        """
        self.map_manager.show_route(
            route_coords, start_loc, end_loc, start_name, end_name
        )