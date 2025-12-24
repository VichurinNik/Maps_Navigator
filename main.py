"""
Главный модуль приложения карт с маршрутизацией.
Координирует взаимодействие между UI, менеджером графов и калькулятором маршрутов.
"""

import sys
import time
from PyQt6.QtWidgets import QApplication

from graph_manager import GraphManager
from route_calculator import RouteCalculator
from ui.main_window import MainWindow
from utils import cleanup_temp_files, show_error_dialog


class MapAppController:
    """
    Основной контроллер приложения для построения маршрутов.

    Отвечает за:
    - Инициализацию компонентов приложения
    - Управление графами для разных типов транспорта
    - Координацию между пользовательским интерфейсом и логикой маршрутизации
    - Обработку запросов на построение маршрутов
    - Управление жизненным циклом приложения
    """

    def __init__(self):
        """
        Инициализирует контроллер приложения.

        Создает:
        - Экземпляр QApplication
        - GraphManager для работы с графами маршрутов
        - RouteCalculator для каждого типа транспорта
        - Главное окно приложения
        """
        self.app = QApplication(sys.argv)
        self.graph_manager = GraphManager()

        # Создаем графы при необходимости
        self.graph_manager.ensure_graphs_exist()

        # Загружаем графы для каждого типа транспорта
        self.graphs = {
            "Машина": self.graph_manager.load_graph("drive"),
            "Велосипед": self.graph_manager.load_graph("bike"),
            "Пешеход": self.graph_manager.load_graph("walk")
        }

        # Создаем калькуляторы маршрутов для каждого графа
        self.route_calculators = {}
        for transport_type, graph in self.graphs.items():
            self.route_calculators[transport_type] = RouteCalculator(graph)

        # Создаем главное окно с callback-функцией для построения маршрутов
        self.window = MainWindow(self.build_route)

    def build_route(self):
        """
        Обрабатывает запрос на построение маршрута.

        Выполняет:
        1. Получение входных данных из интерфейса
        2. Валидацию введенных адресов
        3. Расчет маршрута с использованием соответствующего калькулятора
        4. Отображение маршрута на карте
        5. Вывод информации о маршруте и времени выполнения

        Обрабатывает исключения и обновляет UI в случае ошибок.
        """
        # Получаем данные из интерфейса
        inputs = self.window.get_inputs()
        start_address = inputs['start']
        end_address = inputs['end']
        transport_type = inputs['transport']

        # Проверка ввода
        if not start_address or not end_address:
            self.window.update_info("Введите начальный и конечный адрес")
            return

        try:
            # Устанавливаем состояние загрузки
            self.window.set_loading(True)
            self.window.update_info("Построение маршрута...")

            # Начинаем измерение времени выполнения
            start_time = time.time()

            # Получаем калькулятор для выбранного типа транспорта
            if transport_type not in self.route_calculators:
                self.window.update_info(f"Тип транспорта '{transport_type}' не поддерживается")
                return

            route_calculator = self.route_calculators[transport_type]

            # Рассчитываем маршрут с использованием кэша
            route_coords, route_length_km, orig_coords, dest_coords = route_calculator.calculate_route(
                start_address, end_address, use_cache=True
            )

            if not route_coords:
                self.window.update_info("Маршрут не найден")
                return

            # Отображаем маршрут на карте
            self.window.show_route(
                route_coords,
                orig_coords,
                dest_coords,
                start_address,
                end_address
            )

            # Завершаем измерение времени
            end_time = time.time()
            elapsed_time = end_time - start_time

            # Обновляем информацию о маршруте с временем выполнения
            route_info = route_calculator.calculate_route_info(
                route_length_km, transport_type
            )
            route_info += f"\nВремя построения: {elapsed_time:.2f} секунд"

            # Добавляем информацию о кэше
            cache_info = route_calculator.get_cache_info()
            route_info += f"\nКэш маршрутов: {cache_info['route_cache']['size']} записей"

            self.window.update_info(route_info)

        except Exception as e:
            error_msg = str(e)
            print(f"Ошибка: {error_msg}")
            show_error_dialog(
                self.window,
                "Ошибка",
                f"Ошибка построения маршрута: {error_msg}"
            )
            self.window.update_info(f"Ошибка: {error_msg}")

        finally:
            # Снимаем состояние загрузки независимо от результата
            self.window.set_loading(False)

    def run(self):
        """
        Запускает основное выполнение приложения.

        Выполняет:
        1. Загрузку статической карты в интерфейс
        2. Отображение главного окна
        3. Запуск основного цикла обработки событий Qt
        4. Очистку временных файлов при завершении

        Returns:
            int: Код завершения приложения
        """
        # Загружаем статическую карту
        if not self.window.load_static_map():
            show_error_dialog(
                self.window,
                "Ошибка",
                "Файл карты не найден: map.html\nУбедитесь, что файл находится в той же директории."
            )
            return 1

        # Показываем главное окно
        self.window.show()

        # Запускаем основной цикл приложения
        exit_code = self.app.exec()

        # Очистка временных файлов перед завершением
        cleanup_temp_files()

        sys.exit(exit_code)


def main():
    """
    Точка входа в приложение.

    Создает и запускает экземпляр контроллера приложения.
    """
    app = MapAppController()
    app.run()


if __name__ == "__main__":
    main()