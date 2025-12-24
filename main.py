import sys
import time
from PyQt6.QtWidgets import QApplication

from graph_manager import GraphManager
from route_calculator import RouteCalculator
from ui.main_window import MainWindow
from utils import cleanup_temp_files, show_error_dialog


class MapAppController:
    """Основной контроллер приложения для построения маршрутов.

    Координирует взаимодействие между пользовательским интерфейсом, 
    менеджером графов и калькулятором маршрутов. Управляет жизненным 
    циклом приложения и обработкой запросов на построение маршрутов.

    Attributes:
        app (QApplication): Основное приложение PyQt6.
        graph_manager (GraphManager): Менеджер для работы с графами дорожной сети.
        graphs (dict): Словарь загруженных графов для различных типов транспорта.
        route_calculators (dict): Словарь калькуляторов маршрутов для каждого типа транспорта.
        window (MainWindow): Главное окно приложения.
    """

    def __init__(self):
        """Инициализирует контроллер приложения.

        Создает экземпляры всех необходимых компонентов, загружает графы
        дорожной сети и настраивает пользовательский интерфейс.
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
        """Обрабатывает запрос на построение маршрута.

        Получает данные из пользовательского интерфейса, валидирует их,
        выполняет расчет маршрута с использованием соответствующего калькулятора
        и отображает результат на карте. Включает обработку ошибок и измерение
        времени выполнения.

        Процесс:
            1. Получение входных данных из интерфейса
            2. Валидация введенных данных
            3. Расчет маршрута с использованием кэша
            4. Отображение маршрута на карте
            5. Формирование информационной статистики
            6. Обработка исключений и ошибок

        Raises:
            Exception: Любые исключения, возникающие в процессе построения маршрута,
                      перехватываются и отображаются пользователю.
        """
        # Получаем данные из интерфейса
        inputs = self.window.get_inputs()
        start_address = inputs['start']
        end_address = inputs['end']
        transport_type = inputs['transport']
        mode = inputs['mode']

        # Проверка ввода в зависимости от режима
        if mode == 'address':
            if not start_address or not end_address:
                self.window.update_info("Введите начальный и конечный адрес")
                return
        else:  # mode == 'map'
            if not start_address or not end_address:
                self.window.update_info("Выберите обе точки на карте")
                return

        try:
            # Устанавливаем состояние загрузки
            self.window.set_loading(True)
            self.window._update_status("Построение маршрута...")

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

            # Подготавливаем названия для маркеров
            if mode == 'address':
                start_name = start_address
                end_name = end_address
            else:
                start_name = f"Точка: {orig_coords[0]:.6f}, {orig_coords[1]:.6f}"
                end_name = f"Точка: {dest_coords[0]:.6f}, {dest_coords[1]:.6f}"

            # Отображаем маршрут на карте
            self.window.show_route(
                route_coords,
                orig_coords,
                dest_coords,
                start_name,
                end_name
            )

            # Завершаем измерение времени
            end_time = time.time()
            elapsed_time = end_time - start_time

            # Обновляем информацию о маршруте с временем выполнения
            route_info = route_calculator.calculate_route_info(
                route_length_km, transport_type
            )
            route_info += f" | Время: {elapsed_time:.2f} сек"

            # Добавляем информацию о кэше
            cache_info = route_calculator.get_cache_info()
            route_info += f" | Кэш: {cache_info['route_cache']['size']} зап."

            self.window._update_status(route_info)
            self.window.update_info("Маршрут успешно построен")

        except Exception as e:
            error_msg = str(e)
            print(f"Ошибка: {error_msg}")
            show_error_dialog(
                self.window,
                "Ошибка",
                f"Ошибка построения маршрута: {error_msg}"
            )
            self.window._update_status(f"Ошибка: {error_msg}")
            self.window.update_info("Ошибка построения маршрута")

        finally:
            # Снимаем состояние загрузки независимо от результата
            self.window.set_loading(False)

    def run(self):
        """Запускает основное выполнение приложения.

        Инициализирует пользовательский интерфейс, загружает карту,
        запускает главный цикл событий PyQt6 и выполняет очистку
        ресурсов при завершении работы.

        Returns:
            int: Код завершения приложения (0 - успешно, 1 - ошибка).

        Raises:
            SystemExit: При завершении работы приложения.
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
    """Точка входа в приложение.

    Создает экземпляр контроллера приложения и запускает его выполнение.

    Эта функция:
        1. Создает экземпляр MapAppController
        2. Запускает основной цикл приложения
        3. Возвращает код завершения в операционную систему

    Returns:
        int: Код завершения приложения.
    """
    app = MapAppController()
    app.run()


if __name__ == "__main__":
    main()