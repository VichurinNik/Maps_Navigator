from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout,
    QPushButton, QLabel, QComboBox, QGroupBox,
    QFrame, QLineEdit
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class SidePanel(QWidget):
    """
    Боковая панель управления для настройки параметров маршрута.

    Содержит элементы управления для выбора режима ввода (адрес или карта),
    выбора типа транспорта и отображения статуса выбранных точек.
    """

    def __init__(self):
        """
        Инициализирует боковую панель.

        Устанавливает фиксированную ширину и вызывает инициализацию 
        пользовательского интерфейса.
        """
        super().__init__()
        self.setFixedWidth(220)
        self._init_ui()

    def _init_ui(self):
        """
        Создает и компонует все визуальные элементы панели.

        Настраивает заголовки, выпадающие списки (режим, транспорт),
        группы ввода адресов и информационные блоки для режима карты.
        """
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 15, 10, 15)
        main_layout.setSpacing(15)

        # Заголовок
        title = QLabel("Построение маршрута")
        title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        # Разделитель
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #cccccc;")
        main_layout.addWidget(line)

        # Группа режима ввода
        mode_group = QGroupBox("Режим ввода")
        mode_layout = QVBoxLayout(mode_group)
        mode_layout.setSpacing(5)

        self.mode_selector = QComboBox()
        self.mode_selector.addItems(["По адресу", "На карте"])
        self.mode_selector.currentTextChanged.connect(self._on_mode_changed)
        # ... стили ...
        mode_layout.addWidget(self.mode_selector)
        main_layout.addWidget(mode_group)

        # Группа транспорта
        transport_group = QGroupBox("Тип транспорта")
        transport_layout = QVBoxLayout(transport_group)
        transport_layout.setSpacing(5)

        self.transport_type = QComboBox()
        self.transport_type.addItems(["Пешеход", "Машина", "Велосипед"])
        self.transport_type.setCurrentIndex(1)
        # ... стили ...
        transport_layout.addWidget(self.transport_type)
        main_layout.addWidget(transport_group)

        # Поля ввода для адресного режима
        self.address_inputs = self._create_address_inputs()
        main_layout.addWidget(self.address_inputs)

        # Информация о выбранных точках (для режима карты)
        self.map_points_info = self._create_map_points_info()
        self.map_points_info.setVisible(False)
        main_layout.addWidget(self.map_points_info)

        # Кнопка построения маршрута
        self.route_button = QPushButton("Построить маршрут")
        self.route_button.setFixedHeight(42)
        # ... стили ...
        main_layout.addWidget(self.route_button)

        # Кнопка очистки/сброса
        self.clear_button = QPushButton("Очистить точки")
        self.clear_button.setFixedHeight(38)
        self.clear_button.setVisible(False)
        # ... стили ...
        main_layout.addWidget(self.clear_button)

        main_layout.addStretch()

    def _create_address_inputs(self):
        """
        Создает виджет-контейнер с текстовыми полями для ввода адресов.

        Returns:
            QWidget: Виджет, содержащий QLineEdit для начальной и конечной точек.
        """
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(8)

        layout.addWidget(QLabel("От:"))
        self.start_input = QLineEdit()
        self.start_input.setPlaceholderText("Например: Самара, ул. Ленина 1")
        layout.addWidget(self.start_input)

        layout.addWidget(QLabel("До:"))
        self.end_input = QLineEdit()
        self.end_input.setPlaceholderText("Например: Самара, ул. Гагарина 50")
        layout.addWidget(self.end_input)

        return widget

    def _create_map_points_info(self):
        """
        Создает виджет для отображения координат, выбранных кликом по карте.

        Returns:
            QWidget: Контейнер с метками координат и инструкцией для пользователя.
        """
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(8)

        self.map_instruction = QLabel("Кликните на карте для выбора точек")
        self.map_instruction.setWordWrap(True)
        layout.addWidget(self.map_instruction)

        start_group = QGroupBox("Начальная точка")
        start_layout = QVBoxLayout(start_group)
        self.start_coords_label = QLabel("Не выбрана")
        start_layout.addWidget(self.start_coords_label)
        layout.addWidget(start_group)

        end_group = QGroupBox("Конечная точка")
        end_layout = QVBoxLayout(end_group)
        self.end_coords_label = QLabel("Не выбрана")
        end_layout.addWidget(self.end_coords_label)
        layout.addWidget(end_group)

        return widget

    def _on_mode_changed(self, mode_text):
        """
        Переключает видимость элементов управления при смене режима ввода.

        Args:
            mode_text (str): Выбранный режим ("По адресу" или "На карте").
        """
        is_address_mode = mode_text == "По адресу"
        self.address_inputs.setVisible(is_address_mode)
        self.map_points_info.setVisible(not is_address_mode)
        self.clear_button.setVisible(not is_address_mode)

        if not is_address_mode:
            self.map_instruction.setText("Кликните на карте для выбора точек\n(сначала начало, потом конец)")
            self.clear_button.setText("Очистить точки")
        else:
            self.clear_button.setText("Очистить поля")

    def get_selected_points(self):
        """
        Извлекает и парсит координаты из текстовых меток интерфейса.

        Returns:
            tuple: (start_point, end_point), где каждая точка — это (lat, lon) или None.
        """
        start_text = self.start_coords_label.text()
        end_text = self.end_coords_label.text()

        start_point = None
        end_point = None

        if start_text != "Не выбрана":
            try:
                coords = start_text.split(", ")
                start_point = (float(coords[0]), float(coords[1]))
            except:
                pass

        if end_text != "Не выбрана":
            try:
                coords = end_text.split(", ")
                end_point = (float(coords[0]), float(coords[1]))
            except:
                pass

        return start_point, end_point

    def clear_map_points(self):
        """
        Сбрасывает состояние меток координат и возвращает инструкцию в исходный вид.
        """
        self.start_coords_label.setText("Не выбрана")
        self.end_coords_label.setText("Не выбрана")
        self.map_instruction.setText("Кликните на карте для выбора точек\n(сначала начало, потом конец)")

    def clear_address_fields(self):
        """
        Очищает текст во всех полях ввода адресов.
        """
        self.start_input.clear()
        self.end_input.clear()

    def set_map_point(self, point_type, coords):
        """
        Обновляет текстовое отображение координат для конкретной точки.

        Args:
            point_type (str): Тип точки ('start' или 'end').
            coords (tuple/list): Координаты в формате (широта, долгота).
        """
        if point_type == "start":
            self.start_coords_label.setText(f"{coords[0]:.6f}, {coords[1]:.6f}")
        elif point_type == "end":
            self.end_coords_label.setText(f"{coords[0]:.6f}, {coords[1]:.6f}")

    def set_instruction(self, text):
        """
        Обновляет текст инструкции в блоке выбора точек на карте.

        Args:
            text (str): Сообщение для пользователя.
        """
        self.map_instruction.setText(text)

    def set_clear_button_text(self, text):
        """
        Динамически меняет надпись на кнопке очистки.

        Args:
            text (str): Новый текст кнопки.
        """
        self.clear_button.setText(text)