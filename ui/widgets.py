from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout,
    QLineEdit, QPushButton, QLabel, QComboBox
)
from config import INFO_LABEL_STYLE


class TopPanel(QWidget):

    def __init__(self):
        super().__init__()
        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(8)

        # Тип транспорта
        layout.addWidget(QLabel("Транспорт:"))
        self.transport_type = QComboBox()
        self.transport_type.setFixedWidth(150)
        self.transport_type.addItems(["Пешеход", "Машина", "Велосипед"])
        self.transport_type.setCurrentIndex(1)
        layout.addWidget(self.transport_type)

        # Поле "От"
        layout.addWidget(QLabel("От:"))
        self.start_input = QLineEdit()
        self.start_input.setFixedWidth(280)
        self.start_input.setPlaceholderText("Например: Самара, ул. Ленина 1")
        layout.addWidget(self.start_input)

        # Поле "До"
        layout.addWidget(QLabel("До:"))
        self.end_input = QLineEdit()
        self.end_input.setFixedWidth(280)
        self.end_input.setPlaceholderText("Например: Самара, ул. Гагарина 50")
        layout.addWidget(self.end_input)

        # Кнопка построения маршрута
        self.route_button = QPushButton("Построить маршрут")
        self.route_button.setFixedHeight(40)
        layout.addWidget(self.route_button)

        layout.addStretch()


class BottomPanel(QWidget):
    """Нижняя панель с информацией"""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(40)
        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)

        self.info_label = QLabel("Введите адреса и нажмите 'Построить маршрут'")
        self.info_label.setStyleSheet(INFO_LABEL_STYLE)
        layout.addWidget(self.info_label)
        layout.addStretch()