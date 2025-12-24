import json
import os
from PyQt6.QtCore import QUrl, pyqtSignal, QObject, pyqtSlot
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineSettings
from PyQt6.QtWidgets import QSizePolicy
from PyQt6.QtWebChannel import QWebChannel

from config import STATIC_MAP, ROUTE_MAP


class MapBridge(QObject):
    """Мост для связи между JavaScript и Python через QWebChannel.

    Этот класс предоставляет интерфейс для двусторонней коммуникации
    между Python кодом и JavaScript кодом на веб-страницах с картами.

    Signals:
        point_clicked (float, float): Сигнал, испускаемый при клике
            на карте с координатами точки (широта, долгота).
    """

    point_clicked = pyqtSignal(float, float)

    @pyqtSlot(float, float)
    def js_point_clicked(self, lat, lng):
        """Слот для вызова из JavaScript при клике на карте.

        Args:
            lat (float): Широта кликнутой точки.
            lng (float): Долгота кликнутой точки.

        Emits:
            point_clicked: Сигнал с координатами кликнутой точки.
        """
        self.point_clicked.emit(lat, lng)


class MapManager:
    """Менеджер для управления визуализацией карт в приложении PyQt6.

    Класс отвечает за создание и управление картами Leaflet,
    отображение маршрутов, обработку взаимодействия пользователя
    с картой и интеграцию веб-карт в PyQt6 интерфейс.

    Основные функции:
        - Загрузка статических карт с возможностью выбора точек
        - Отображение маршрутов с полилиниями и маркерами
        - Двусторонняя связь между Python и JavaScript
        - Управление элементами карты через JavaScript API

    Attributes:
        webview (QWebEngineView): Виджет веб-движка для отображения карт.
        map_bridge (MapBridge): Экземпляр моста для связи с JavaScript.
        channel (QWebChannel): Канал связи для QWebChannel.
    """

    def __init__(self):
        """Инициализирует экземпляр MapManager и настраивает веб-движок.

        Создает все необходимые компоненты для работы с картами:
            - QWebEngineView для отображения веб-контента
            - MapBridge для связи с JavaScript
            - Настраивает QWebChannel для двусторонней коммуникации
        """
        self.webview = QWebEngineView()
        self.map_bridge = MapBridge()
        self._setup_webview()
        self._setup_webchannel()

    def _setup_webview(self):
        """Настраивает политики изменения размера и права доступа для QWebEngineView.

        Устанавливает:
            - Расширяемую политику размера для адаптивного дизайна
            - Разрешения на доступ к локальным и удаленным ресурсам
            - Аппаратное ускорение для улучшения производительности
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
        # Улучшаем производительность
        self.webview.settings().setAttribute(
            QWebEngineSettings.WebAttribute.Accelerated2dCanvasEnabled,
            True
        )

    def _setup_webchannel(self):
        """Настраивает QWebChannel для связи JavaScript-Python.

        Регистрирует объект моста (MapBridge) в канале связи,
        чтобы JavaScript код мог вызывать методы Python.
        """
        self.channel = QWebChannel()
        self.channel.registerObject('bridge', self.map_bridge)
        self.webview.page().setWebChannel(self.channel)

    def load_static_map(self):
        """Загружает статическую карту с возможностью выбора точек кликом.

        Генерирует HTML-код для интерактивной карты, поддерживающей:
            - Клики для выбора точек
            - Временные визуальные маркеры
            - Инструкции для пользователя

        Returns:
            bool: True если карта успешно загружена, False в случае ошибки.

        Note:
            При ошибке генерации карты пытается загрузить резервный
            статический файл из STATIC_MAP.
        """
        try:
            html_content = self._generate_static_map_html()

            temp_file = "temp_map.html"
            with open(temp_file, "w", encoding="utf-8") as f:
                f.write(html_content)

            url = QUrl.fromLocalFile(os.path.abspath(temp_file))
            self.webview.load(url)
            return True

        except Exception as e:
            print(f"Ошибка загрузки статической карты: {e}")
            if os.path.exists(STATIC_MAP):
                url = QUrl.fromLocalFile(os.path.abspath(STATIC_MAP))
                self.webview.load(url)
                return True
            return False

    def show_route(self, route_coords, start_loc, end_loc, start_name, end_name):
        """Генерирует HTML-страницу с маршрутом и отображает её в виджете.

        Создает карту с визуализацией маршрута, включая:
            - Полилинию маршрута
            - Маркеры начальной и конечной точек
            - Информационные всплывающие окна
            - Автоматическое масштабирование под маршрут

        Args:
            route_coords (list): Список координат точек маршрута [(lat, lon), ...].
            start_loc (tuple): Координаты начальной точки (широта, долгота).
            end_loc (tuple): Координаты конечной точки (широта, долгота).
            start_name (str): Название/описание начальной точки.
            end_name (str): Название/описание конечной точки.

        Raises:
            Exception: Если не удалось сгенерировать или отобразить карту маршрута.
        """
        try:
            route_js = [[lat, lon] for lat, lon in route_coords]
            html_content = self._generate_map_html(
                route_js, start_loc, end_loc, start_name, end_name
            )

            with open(ROUTE_MAP, "w", encoding="utf-8") as f:
                f.write(html_content)

            self.webview.load(QUrl.fromLocalFile(os.path.abspath(ROUTE_MAP)))

        except Exception as e:
            raise Exception(f"Ошибка отображения карты: {e}")

    def _generate_static_map_html(self):
        """Генерирует HTML для статической карты с поддержкой кликов.

        Returns:
            str: HTML код карты с интерактивными функциями:
                - Выбор точек кликом
                - Временные маркеры
                - Инструкции для пользователя
                - Интеграция QWebChannel
        """
        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Карта</title>
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.7.1/dist/leaflet.css" />
            <script src="https://unpkg.com/leaflet@1.7.1/dist/leaflet.js"></script>
            <script src="qrc:///qtwebchannel/qwebchannel.js"></script>
            <style>
                html, body { height: 100%; margin:0; padding:0; }
                #map { 
                    height: 100%; 
                    width: 100%; 
                    border: 3px solid #0066ff;
                    border-radius: 4px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }
                .click-instruction {
                    position: absolute;
                    top: 10px;
                    left: 50%;
                    transform: translateX(-50%);
                    z-index: 1000;
                    background: rgba(255, 255, 255, 0.95);
                    padding: 8px 16px;
                    border-radius: 4px;
                    border: 2px solid #0066ff;
                    font-weight: bold;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.2);
                    display: none;
                    font-size: 12px;
                    color: #0066ff;
                }
                .temp-marker {
                    background-color: #0066ff;
                    width: 12px;
                    height: 12px;
                    border-radius: 50%;
                    border: 2px solid white;
                    box-shadow: 0 0 5px rgba(0,0,0,0.5);
                }
            </style>
        </head>
        <body>
            <div id="map"></div>
            <div id="instruction" class="click-instruction">
                Кликните для выбора точки на карте
            </div>
            <script>
                var map = L.map('map').setView([53.2122655, 50.1943174], 13);
                L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                    attribution: '© OpenStreetMap contributors'
                }).addTo(map);

                var markers = {
                    start: null,
                    end: null
                };

                // Инициализация QWebChannel
                new QWebChannel(qt.webChannelTransport, function(channel) {
                    window.bridge = channel.objects.bridge;

                    // Обработчик кликов по карте
                    map.on('click', function(e) {
                        var lat = e.latlng.lat;
                        var lng = e.latlng.lng;

                        // Отправляем координаты в Python через QWebChannel
                        if (window.bridge && window.bridge.js_point_clicked) {
                            window.bridge.js_point_clicked(lat, lng);
                        }

                        // Показываем временный маркер
                        var icon = L.divIcon({
                            className: 'temp-marker',
                            iconSize: [12, 12],
                            iconAnchor: [6, 6]
                        });

                        var marker = L.marker([lat, lng], { icon: icon }).addTo(map);

                        // Удаляем маркер через 0.5 секунды
                        setTimeout(function() {
                            map.removeLayer(marker);
                        }, 500);
                    });
                });

                // Показываем инструкцию при наведении на карту
                map.getContainer().addEventListener('mouseenter', function() {
                    document.getElementById('instruction').style.display = 'block';
                });

                map.getContainer().addEventListener('mouseleave', function() {
                    document.getElementById('instruction').style.display = 'none';
                });

                // Функции для управления маркерами из Python
                window.addMarker = function(type, lat, lng, label) {
                    if (markers[type]) {
                        map.removeLayer(markers[type]);
                    }

                    var color = type === 'start' ? '#28a745' : '#dc3545';
                    var icon = L.divIcon({
                        className: 'custom-marker',
                        html: '<div style="background-color:' + color + '; width: 14px; height: 14px; border-radius: 50%; border: 2px solid white; box-shadow: 0 0 5px rgba(0,0,0,0.5);"></div>',
                        iconSize: [14, 14],
                        iconAnchor: [7, 7]
                    });

                    markers[type] = L.marker([lat, lng], { icon: icon })
                        .addTo(map)
                        .bindPopup('<b>' + (type === 'start' ? 'Старт' : 'Финиш') + ':</b><br>' + label);
                };

                window.clearMarkers = function() {
                    for (var type in markers) {
                        if (markers[type]) {
                            map.removeLayer(markers[type]);
                            markers[type] = null;
                        }
                    }
                };
            </script>
        </body>
        </html>
        '''

    def _generate_map_html(self, route_js, start_loc, end_loc, start_name, end_name):
        """Формирует строку HTML/JavaScript кода для библиотеки Leaflet.

        Args:
            route_js (list): Список координат маршрута в формате [[lat, lon], ...].
            start_loc (tuple): Координаты начальной точки.
            end_loc (tuple): Координаты конечной точки.
            start_name (str): Название начальной точки.
            end_name (str): Название конечной точки.

        Returns:
            str: HTML код для отображения карты с маршрутом.

        Note:
            Экранирует специальные символы в названиях для безопасной
            вставки в JavaScript строки.
        """
        start_name_escaped = start_name.replace('"', '&quot;').replace("'", "&#39;")
        end_name_escaped = end_name.replace('"', '&quot;').replace("'", "&#39;")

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
                #map {{ 
                    height: 100%; 
                    width: 100%; 
                    border: 3px solid #28a745;
                    border-radius: 4px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                .route-info {{
                    background: rgba(255, 255, 255, 0.9);
                    padding: 6px 10px;
                    border-radius: 4px;
                    border: 1px solid #28a745;
                    font-size: 12px;
                    font-weight: bold;
                    color: #28a745;
                }}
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
                    color: '#0066ff',
                    weight: 5,
                    opacity: 0.8,
                    smoothFactor: 1
                }}).addTo(map);

                // Стартовый маркер
                L.marker(startPoint, {{
                    icon: L.divIcon({{
                        className: 'start-marker',
                        html: '<div style="background-color:#28a745; width: 16px; height: 16px; border-radius: 50%; border: 2px solid white; box-shadow: 0 0 6px rgba(0,0,0,0.5);"></div>',
                        iconSize: [16, 16],
                        iconAnchor: [8, 8]
                    }})
                }}).addTo(map)
                    .bindPopup("<b>Старт:</b><br>{start_name_escaped}")
                    .openPopup();

                // Конечный маркер
                L.marker(endPoint, {{
                    icon: L.divIcon({{
                        className: 'end-marker',
                        html: '<div style="background-color:#dc3545; width: 16px; height: 16px; border-radius: 50%; border: 2px solid white; box-shadow: 0 0 6px rgba(0,0,0,0.5);"></div>',
                        iconSize: [16, 16],
                        iconAnchor: [8, 8]
                    }})
                }}).addTo(map)
                    .bindPopup("<b>Финиш:</b><br>{end_name_escaped}");

                // Подгонка карты под границы маршрута
                map.fitBounds(polyline.getBounds(), {{padding: [20, 20]}});

                // Информационная панель (просто значок в правом нижнем углу)
                var routeInfo = L.control({{position: 'bottomright'}});
                routeInfo.onAdd = function(map) {{
                    var div = L.DomUtil.create('div', 'route-info');
                    div.innerHTML = '<div class="route-info">✓</div>';
                    return div;
                }};
                routeInfo.addTo(map);
            </script>
        </body>
        </html>
        """

    def add_marker_to_map(self, point_type, lat, lng, label=""):
        """Добавляет маркер на карту через JavaScript.

        Args:
            point_type (str): Тип маркера ('start' или 'end').
            lat (float): Широта точки.
            lng (float): Долгота точки.
            label (str, optional): Текст для всплывающей подсказки маркера.
        """
        js_code = f"""
        if (typeof window.addMarker === 'function') {{
            window.addMarker('{point_type}', {lat}, {lng}, '{label}');
        }}
        """
        self.webview.page().runJavaScript(js_code)

    def clear_markers_from_map(self):
        """Удаляет все маркеры с карты через JavaScript."""
        js_code = """
        if (typeof window.clearMarkers === 'function') {
            window.clearMarkers();
        }
        """
        self.webview.page().runJavaScript(js_code)

    def get_widget(self):
        """Возвращает виджет карты для встраивания в макет.

        Returns:
            QWebEngineView: Виджет веб-движка с отображением карты.
        """
        return self.webview