from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame,
    QLabel, QPushButton
)
from PyQt6.QtGui import QIcon
from config import APP_STYLESHEET
from side_panel import SidePanel
from map_manager import MapManager


class MainWindow(QWidget):
    """Главное окно приложения для построения маршрутов.

    Координирует взаимодействие между боковой панелью управления,
    отображением карты и обработкой пользовательского ввода.
    Отвечает за визуальное отображение маршрутов и управление
    состояниями приложения.

    Attributes:
        route_handler (function): Callback-функция для построения маршрута.
        next_point_type (str): Тип следующей точки для выбора ('start' или 'end').
        map_selected_points (dict): Словарь выбранных на карте точек.
        current_route_exists (bool): Флаг существования текущего маршрута.
        side_panel (SidePanel): Боковая панель с элементами управления.
        map_manager (MapManager): Менеджер для работы с картами.
        info_label (QLabel): Метка для отображения информационных сообщений.
        status_label (QLabel): Метка для отображения статуса приложения.
        state_indicator (QLabel): Индикатор состояния приложения.
    """

    def __init__(self, route_handler):
        """Инициализирует главное окно приложения.

        Args:
            route_handler (function): Функция, вызываемая для построения маршрута
                                     при нажатии соответствующей кнопки.
        """
        super().__init__()
        self.route_handler = route_handler
        self.next_point_type = 'start'
        self.map_selected_points = {'start': None, 'end': None}
        self.current_route_exists = False
        self._init_ui()

    def _init_ui(self):
        """Инициализирует пользовательский интерфейс окна.

        Создает и настраивает все элементы интерфейса:
            - Главный макет с разделением на боковую панель и область карты
            - Боковую панель с элементами управления
            - Область отображения карты с информационной и статусной панелями
            - Разделитель между панелями
            - Индикаторы состояния
        """
        self.setWindowTitle("Карта и маршруты")
        self.resize(1200, 700)
        self.setMinimumSize(900, 600)

        try:
            self.setWindowIcon(QIcon("map.ico"))
        except FileNotFoundError:
            pass

        self.setStyleSheet(APP_STYLESHEET)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Боковая панель слева
        self.side_panel = SidePanel()
        self.side_panel.route_button.clicked.connect(self._on_build_route)
        self.side_panel.clear_button.clicked.connect(self._clear_or_reset)
        main_layout.addWidget(self.side_panel)

        # Разделитель
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setStyleSheet("""
            QFrame {
                background-color: #e0e0e0;
                border: none;
            }
        """)
        separator.setFixedWidth(1)
        main_layout.addWidget(separator)

        # Правая часть с картой
        right_container = QWidget()
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # Информационная панель сверху (упрощенная, без кнопки сброса)
        self.info_panel = self._create_info_panel()
        right_layout.addWidget(self.info_panel)

        # Карта
        self.map_manager = MapManager()
        self.map_manager.map_bridge.point_clicked.connect(self._on_map_clicked)
        right_layout.addWidget(self.map_manager.get_widget(), stretch=1)

        # Статусная панель внизу
        self.status_panel = self._create_status_panel()
        right_layout.addWidget(self.status_panel)

        main_layout.addWidget(right_container, stretch=1)

    def _create_info_panel(self):
        """Создает упрощенную информационную панель без кнопки сброса.

        Returns:
            QWidget: Виджет информационной панели с меткой для сообщений.
        """
        panel = QWidget()
        panel.setFixedHeight(40)
        panel.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                border-bottom: 1px solid #dee2e6;
            }
        """)

        layout = QHBoxLayout(panel)
        layout.setContentsMargins(15, 0, 15, 0)

        self.info_label = QLabel("Выберите точки маршрута")
        self.info_label.setStyleSheet("""
            QLabel {
                color: #333333;
                font-weight: bold;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.info_label)

        layout.addStretch()

        return panel

    def _create_status_panel(self):
        """Создает статусную панель внизу окна.

        Returns:
            QWidget: Виджет статусной панели с меткой состояния
                    и индикатором текущего статуса.
        """
        panel = QWidget()
        panel.setFixedHeight(50)
        panel.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                border-top: 1px solid #dee2e6;
            }
        """)

        layout = QHBoxLayout(panel)
        layout.setContentsMargins(15, 0, 15, 0)

        self.status_label = QLabel("Готов к работе")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #666666;
                font-size: 13px;
                padding: 8px;
                background-color: #f8f9fa;
                border-radius: 4px;
                border: 1px solid #dee2e6;
            }
        """)
        layout.addWidget(self.status_label)

        layout.addStretch()

        self.state_indicator = QLabel("●")
        self.state_indicator.setStyleSheet("""
            QLabel {
                color: #28a745;
                font-size: 18px;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.state_indicator)

        return panel

    def _on_map_clicked(self, lat, lng):
        """Обработчик кликов по карте.

        Вызывается при клике пользователя на карту в режиме выбора точек.
        Управляет последовательностью выбора начальной и конечной точек,
        добавляет маркеры на карту и обновляет интерфейс.

        Args:
            lat (float): Широта кликнутой точки.
            lng (float): Долгота кликнутой точки.
        """
        # Если есть построенный маршрут, сбрасываем его
        if self.current_route_exists:
            self._reset_route()

        # Проверяем, активен ли режим выбора на карте
        if self.side_panel.mode_selector.currentText() != "На карте":
            return

        point_type = self.next_point_type
        self.map_selected_points[point_type] = (lat, lng)

        self.side_panel.set_map_point(point_type, (lat, lng))

        label = "Начало" if point_type == 'start' else "Конец"
        self.map_manager.add_marker_to_map(point_type, lat, lng, label)

        if point_type == 'start':
            self.next_point_type = 'end'
            self.side_panel.set_instruction("Теперь выберите конечную точку на карте")
            self.info_label.setText("Выбрана начальная точка")
        else:
            self.next_point_type = 'start'
            self.side_panel.set_instruction("Обе точки выбраны. Нажмите 'Построить маршрут'")
            self.info_label.setText("Выбраны обе точки. Нажмите 'Построить маршрут'")

        self._update_status(f"Выбрана {point_type} точка: {lat:.6f}, {lng:.6f}")

    def _on_build_route(self):
        """Обработчик нажатия кнопки построения маршрута.

        Устанавливает флаг существования маршрута, обновляет текст кнопки
        очистки и вызывает переданный route_handler для построения маршрута.
        """
        self.current_route_exists = True
        self.side_panel.set_clear_button_text("Сбросить маршрут")
        self.route_handler()

    def _clear_or_reset(self):
        """Очищает точки или сбрасывает маршрут в зависимости от состояния.

        Определяет текущее состояние приложения и выполняет соответствующее
        действие: если маршрут построен - сбрасывает его, иначе очищает
        точки в текущем режиме.
        """
        if self.current_route_exists:
            self._reset_route()
        else:
            self._clear_current_mode()

    def _clear_current_mode(self):
        """Очищает данные в зависимости от текущего режима.

        В зависимости от выбранного режима работы ("По адресу" или "На карте")
        очищает соответствующие элементы интерфейса и данные.
        """
        mode_text = self.side_panel.mode_selector.currentText()

        if mode_text == "По адресу":
            self.side_panel.clear_address_fields()
            self._update_status("Поля ввода очищены")
            self.info_label.setText("Введите адреса")
        else:  # "На карте"
            self._clear_map_points()

    def _clear_map_points(self):
        """Очищает выбранные на карте точки.

        Сбрасывает состояние выбора точек, очищает метки на карте
        и обновляет интерфейс для нового выбора.
        """
        self.map_selected_points = {'start': None, 'end': None}
        self.next_point_type = 'start'
        self.side_panel.clear_map_points()
        self.map_manager.clear_markers_from_map()
        self._update_status("Точки очищены. Выберите новые точки на карте")
        self.info_label.setText("Выберите точки маршрута")

    def _reset_route(self):
        """Сбрасывает построенный маршрут.

        Возвращает приложение в исходное состояние:
            - Сбрасывает флаг построенного маршрута
            - Обновляет текст кнопки очистки
            - Загружает статическую карту
            - Очищает данные в зависимости от текущего режима
            - Обновляет статусные сообщения
        """
        self.current_route_exists = False
        self.side_panel.set_clear_button_text("Очистить точки")
        self.map_manager.load_static_map()

        mode_text = self.side_panel.mode_selector.currentText()
        if mode_text == "На карте":
            self._clear_map_points()
        else:
            self.side_panel.clear_address_fields()
            self.info_label.setText("Введите адреса")

        self._update_status("Маршрут сброшен. Выберите новые точки")

    def get_inputs(self):
        """Получает введенные пользователем данные.

        В зависимости от выбранного режима собирает данные:
            - В режиме "По адресу": получает текст из полей ввода
            - В режиме "На карте": получает координаты выбранных точек

        Returns:
            dict: Словарь с входными данными:
                - start (str): Начальная точка (адрес или координаты)
                - end (str): Конечная точка (адрес или координаты)
                - transport (str): Выбранный тип транспорта
                - mode (str): Режим ввода ('address' или 'map')
        """
        mode_text = self.side_panel.mode_selector.currentText()
        mode = 'address' if mode_text == "По адресу" else 'map'

        if mode == 'address':
            start = self.side_panel.start_input.text().strip()
            end = self.side_panel.end_input.text().strip()
        else:
            start_point, end_point = self.side_panel.get_selected_points()
            start = f"{start_point[0]}, {start_point[1]}" if start_point else ""
            end = f"{end_point[0]}, {end_point[1]}" if end_point else ""

        return {
            'start': start,
            'end': end,
            'transport': self.side_panel.transport_type.currentText(),
            'mode': mode
        }

    def _update_status(self, text):
        """Обновляет текст в статусной панели.

        Args:
            text (str): Текст для отображения в статусной панели.
        """
        self.status_label.setText(text)

    def update_info(self, text):
        """Обновляет информацию в верхней панели.

        Args:
            text (str): Текст для отображения в информационной панели.
        """
        self.info_label.setText(text)

    def set_loading(self, loading):
        """Устанавливает состояние загрузки.

        Изменяет состояние интерфейса при выполнении длительных операций:
            - Блокирует/разблокирует кнопки управления
            - Меняет текст кнопки построения маршрута
            - Обновляет индикатор состояния
            - Обновляет статусную информацию

        Args:
            loading (bool): Флаг состояния загрузки (True - идет загрузка,
                          False - операция завершена).
        """
        self.side_panel.route_button.setEnabled(not loading)
        self.side_panel.clear_button.setEnabled(not loading)

        self.side_panel.route_button.setText(
            "Построение..." if loading else "Построить маршрут"
        )

        if loading:
            self.state_indicator.setStyleSheet("""
                QLabel {
                    color: #ffc107;
                    font-size: 18px;
                    font-weight: bold;
                }
            """)
            self.state_indicator.setText("●")
            self._update_status("Построение маршрута...")
        else:
            self.state_indicator.setStyleSheet("""
                QLabel {
                    color: #28a745;
                    font-size: 18px;
                    font-weight: bold;
                }
            """)
            self.state_indicator.setText("●")

    def load_static_map(self):
        """Загружает статическую карту.

        Returns:
            bool: True если карта успешно загружена, False в случае ошибки.
        """
        return self.map_manager.load_static_map()

    def show_route(self, route_coords, start_loc, end_loc, start_name, end_name):
        """Отображает маршрут на карте.

        Args:
            route_coords (list): Список координат точек маршрута.
            start_loc (tuple): Координаты начальной точки.
            end_loc (tuple): Координаты конечной точки.
            start_name (str): Название начальной точки.
            end_name (str): Название конечной точки.
        """
        self.map_manager.show_route(
            route_coords, start_loc, end_loc, start_name, end_name
        )
        self.info_label.setText("Маршрут построен")