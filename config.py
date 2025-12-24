
INITIAL_LOCATION = [53.2122655, 50.1943174]  # Самара
STATIC_MAP = "map.html"
ROUTE_MAP = "route.html"

GRAPH_FILES = {
    "drive": "samara_drive.graphml",
    "walk": "samara_walk.graphml",
    "bike": "graph_bike.graphml"
}

DISTANCE = 20000

APP_STYLESHEET = """
    /* Основные стили */
    QWidget { 
        background-color: white; 
        color: #333333; 
        font-family: 'Segoe UI', Arial, sans-serif;
    }

    /* Кнопки */
    QPushButton { 
        background-color: #0066ff; 
        color: white; 
        font-weight: 600;
        border: none;
        border-radius: 8px;
        padding: 10px;
        font-size: 14px;
    }
    QPushButton:hover { 
        background-color: #0055dd; 
    }
    QPushButton:disabled { 
        background-color: #e0e0e0; 
        color: #999999;
    }
    QPushButton:pressed { 
        background-color: #0044bb; 
    }

    /* Поля ввода и выпадающие списки */
    QLineEdit, QComboBox { 
        background-color: white; 
        color: #333333; 
        border: 2px solid #dddddd;
        border-radius: 6px;
        padding: 10px;
        font-size: 13px;
        min-height: 40px;
        selection-background-color: #0066ff;
        selection-color: white;
    }
    QLineEdit:focus, QComboBox:focus { 
        border: 2px solid #0066ff;
        background-color: #f8fbff;
    }
    QLineEdit:hover, QComboBox:hover { 
        border: 2px solid #bbbbbb;
    }
    QLineEdit:disabled, QComboBox:disabled { 
        background-color: #f5f5f5; 
        color: #999999;
    }

    /* Выпадающий список - стрелка */
    QComboBox::drop-down {
        border: none;
        width: 25px;
    }
    QComboBox::down-arrow {
        image: none;
        border-left: 6px solid transparent;
        border-right: 6px solid transparent;
        border-top: 6px solid #666666;
        width: 0;
        height: 0;
    }
    QComboBox::down-arrow:on { /* когда открыт */
        border-top: none;
        border-bottom: 6px solid #666666;
    }
    QComboBox QAbstractItemView {
        border: 2px solid #dddddd;
        border-radius: 6px;
        background-color: white;
        selection-background-color: #0066ff;
        selection-color: white;
        outline: none;
        font-size: 13px;
    }

    /* Метки */
    QLabel { 
        color: #444444; 
        font-size: 13px;
    }

    /* Группы */
    QGroupBox {
        font-weight: 600;
        font-size: 13px;
        border: 2px solid #e8e8e8;
        border-radius: 8px;
        margin-top: 12px;
        padding-top: 15px;
        background-color: #fafafa;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        subcontrol-position: top left;
        left: 15px;
        padding: 0 10px 0 10px;
        color: #555555;
    }

    /* Разделители */
    QFrame[frameShape="4"] { /* HLine */
        border: none;
        border-top: 1px solid #e8e8e8;
        margin: 5px 0;
    }
    QFrame[frameShape="5"] { /* VLine */
        border: none;
        border-left: 1px solid #e8e8e8;
        margin: 0 5px;
    }
"""
