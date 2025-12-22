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
    QWidget { background-color: white; color: black; }
    QPushButton { 
        background-color: #0066ff; 
        color: white; 
        font-weight: bold;
        border: none;
        border-radius: 4px;
        padding: 8px 16px;
    }
    QPushButton:hover { background-color: #0055dd; }
    QPushButton:disabled { background-color: #cccccc; color: #666666; }
    QLineEdit, QComboBox { 
        background-color: white; 
        color: black; 
        border: 1px solid #cccccc;
        border-radius: 4px;
        padding: 6px;
    }
    QLabel { color: black; }
"""

INFO_LABEL_STYLE = """
    background-color: #f8f9fa;
    padding: 6px;
    border-radius: 4px;
    font-weight: bold;
    color: #333333;
    border: 1px solid #dee2e6;
"""