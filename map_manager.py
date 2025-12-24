import json
import os
from PyQt6.QtCore import QUrl
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineSettings
from PyQt6.QtWidgets import QSizePolicy

from config import STATIC_MAP, ROUTE_MAP


class MapManager:
    """
    Менеджер для управления визуализацией карт в приложении PyQt6.

    Класс отвечает за инициализацию компонента QWebEngineView, генерацию
    динамического HTML-контента с библиотекой Leaflet.js и отображение
    маршрутов на интерактивной карте.

    Attributes:
        webview (QWebEngineView): Виджет браузера для отображения карты.
    """

    def __init__(self):
        """Инициализирует экземпляр MapManager и настраивает веб-движок."""
        self.webview = QWebEngineView()
        self._setup_webview()

    def _setup_webview(self):
        """
        Настраивает политики изменения размера и права доступа для QWebEngineView.
        Разрешает доступ к локальным файлам и удаленным URL для загрузки тайлов OSM.
        """
        self.webview.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        self.webview.settings().setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls,
            True
        )
        self.webview.settings().setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls,
            True
        )

    def load_static_map(self):
        """
        Загружает статическую карту (начальный экран) из файла, указанного в конфиге.

        Returns:
            bool: True, если файл карты существует и загрузка началась, иначе False.
        """
        if os.path.exists(STATIC_MAP):
            url = QUrl.fromLocalFile(os.path.abspath(STATIC_MAP))
            self.webview.load(url)
            return True
        return False

    def show_route(self, route_coords, start_loc, end_loc, start_name, end_name):
        """
        Генерирует HTML-страницу с маршрутом и отображает её в виджете.

        Args:
            route_coords (list): Список координат пути [(lat, lon), ...].
            start_loc (tuple): Координаты точки старта (lat, lon).
            end_loc (tuple): Координаты точки финиша (lat, lon).
            start_name (str): Название адреса отправления для всплывающего окна.
            end_name (str): Название адреса назначения для всплывающего окна.

        Raises:
            Exception: Если не удалось записать временный HTML-файл или обновить карту.
        """
        try:
            # Подготовка данных для JavaScript
            route_js = [[lat, lon] for lat, lon in route_coords]

            # Генерация HTML с картой
            html_content = self._generate_map_html(
                route_js, start_loc, end_loc, start_name, end_name
            )

            # Сохранение и загрузка HTML
            with open(ROUTE_MAP, "w", encoding="utf-8") as f:
                f.write(html_content)

            self.webview.load(QUrl.fromLocalFile(os.path.abspath(ROUTE_MAP)))

        except Exception as e:
            raise Exception(f"Ошибка отображения карты: {e}")

    def _generate_map_html(self, route_js, start_loc, end_loc, start_name, end_name):
        """
        Формирует строку HTML/JavaScript кода для библиотеки Leaflet.

        Создает интерактивную карту, рисует синюю линию маршрута,
        расставляет маркеры старта/финиша и автоматически масштабирует обзор.

        Args:
            route_js (list): JSON-совместимый список координат пути.
            start_loc (tuple): Точка старта [lat, lon].
            end_loc (tuple): Точка финиша [lat, lon].
            start_name (str): Имя начальной точки.
            end_name (str): Имя конечной точки.

        Returns:
            str: Полный HTML-код страницы.
        """
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Маршрут</title>
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.7.1/dist/leaflet.css" />
            <script src="https://unpkg.com/leaflet@1.7.1/dist/leaflet.js"></script>
            <style>
                html, body {{ height: 100%; margin:0; padding:0; }}
                #map {{ height: 100%; width: 100%; }}
            </style>
        </head>
        <body>
            <div id="map"></div>
            <script>
                var routeCoords = {json.dumps(route_js)};
                var startPoint = [{start_loc[0]}, {start_loc[1]}];
                var endPoint = [{end_loc[0]}, {end_loc[1]}];

                var map = L.map('map');
                L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                    attribution: '© OpenStreetMap contributors'
                }}).addTo(map);

                // Полилиния маршрута
                var polyline = L.polyline(routeCoords, {{
                    color: 'blue',
                    weight: 6,
                    opacity: 0.7,
                    smoothFactor: 1
                }}).addTo(map);

                // Маркеры
                L.marker(startPoint).addTo(map)
                    .bindPopup("<b>Старт:</b><br>{start_name}")
                    .openPopup();

                L.marker(endPoint).addTo(map)
                    .bindPopup("<b>Финиш:</b><br>{end_name}");

                // Подгонка карты под границы маршрута
                map.fitBounds(polyline.getBounds(), {{padding: [20, 20]}});

                // Информационная панель
                var routeInfo = L.control({{position: 'bottomright'}});
                routeInfo.onAdd = function(map) {{
                    var div = L.DomUtil.create('div', 'route-info');
                    div.innerHTML = '<div style="background: white; padding: 8px; border-radius: 4px; border: 1px solid #ccc;">Маршрут построен</div>';
                    return div;
                }};
                routeInfo.addTo(map);
            </script>
        </body>
        </html>
        """

    def get_widget(self):
        """
        Возвращает виджет карты для встраивания в макет (Layout) основного окна.

        Returns:
            QWebEngineView: Экземпляр виджета браузера.
        """
        return self.webview