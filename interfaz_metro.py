from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import algoritmo
from PySide6.QtCore import QUrl
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtWebEngineWidgets import QWebEngineView


LINE_COLORS = {
    "1": "#e53935",
    "2": "#1565c0",
    "3": "#00897b",
}

ALGORITHM_STATION_NAMES = {
    ("1", "Cuauhtémoc"): "Cuauhtémoc (Linea 1)",
    ("1", "Félix U. Gómez"): "Félix U. Gómez (Linea 1)",
    ("2", "Tapia"): "Santiago Tapia",
    ("2", "Cuauhtémoc"): "Cuauhtémoc (Linea 2)",
    ("2", "General I. Zaragoza"): "General Ignacio Zaragoza (Linea 2)",
    ("3", "Félix U. Gómez"): "Félix U. Gómez (Linea 3)",
    ("3", "General I. Zaragoza"): "General Ignacio Zaragoza (Linea 3)",
}


def load_stations() -> list[dict[str, str | float]]:
    stations_dir = Path(__file__).resolve().parent / "Estaciones"
    station_files = sorted(stations_dir.glob("Estaciones_Linea*.txt"))
    if not station_files:
        raise FileNotFoundError(f"No se encontraron archivos de estaciones en {stations_dir}")

    stations: list[dict[str, str | float]] = []
    for station_file in station_files:
        match = re.fullmatch(r"Estaciones_Linea(\d+)", station_file.stem)
        if match is None:
            continue

        line = match.group(1)
        color = LINE_COLORS.get(line, "#6b7280")
        for line_number, raw_line in enumerate(
            station_file.read_text(encoding="utf-8-sig").splitlines(), start=1
        ):
            if not raw_line.strip():
                continue
            if ":" not in raw_line:
                raise ValueError(
                    f"Formato inválido en {station_file.name}, línea {line_number}: "
                    "se esperaba «Estación: latitud, longitud»."
                )

            name, coordinates = raw_line.split(":", maxsplit=1)
            parts = coordinates.split(",")
            if len(parts) != 2:
                raise ValueError(
                    f"Coordenadas inválidas en {station_file.name}, línea {line_number}."
                )
            try:
                latitude, longitude = (float(part.strip()) for part in parts)
            except ValueError as error:
                raise ValueError(
                    f"Coordenadas inválidas en {station_file.name}, línea {line_number}."
                ) from error

            if not name.strip() or not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
                raise ValueError(
                    f"Datos de estación inválidos en {station_file.name}, línea {line_number}."
                )

            stations.append(
                {
                    "name": name.strip(),
                    "latitude": latitude,
                    "longitude": longitude,
                    "line": line,
                    "color": color,
                }
            )

    if not stations:
        raise ValueError(f"No hay estaciones válidas en {stations_dir}.")
    return stations


def build_station_index(
    stations: list[dict[str, str | float]],
) -> dict[int, dict[str, str | float]]:
    stations_by_index: dict[int, dict[str, str | float]] = {}
    for station in stations:
        station_index = algorithm_station_index(station)
        if station_index in stations_by_index:
            raise ValueError(
                f"La estación «{algoritmo.index_estacion[station_index]}» está duplicada."
            )
        stations_by_index[station_index] = station

    if set(stations_by_index) != set(algoritmo.index_estacion):
        raise ValueError("Las estaciones de los archivos no coinciden con algoritmo.py.")
    return stations_by_index


def algorithm_station_index(station: dict[str, str | float]) -> int:
    line = str(station["line"])
    name = str(station["name"])
    algorithm_name = ALGORITHM_STATION_NAMES.get((line, name), name)
    station_index = algoritmo.estacion_index.get(algorithm_name)
    if station_index is None:
        raise ValueError(
            f"La estación «{name}» de la línea {line} no existe en algoritmo.py."
        )
    return station_index


def build_map_html(stations: list[dict[str, str | float]]) -> str:
    map_stations = [
        {**station, "index": algorithm_station_index(station)}
        for station in stations
    ]
    station_data = json.dumps(map_stations, ensure_ascii=False).replace("<", "\\u003c")
    line_colors = json.dumps(LINE_COLORS)
    return (
        MAP_HTML.replace("__STATIONS__", station_data)
        .replace("__LINE_COLORS__", line_colors)
    )


MAP_HTML = r"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Metro de Monterrey</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
  <style>
    html, body, #map { width: 100%; height: 100%; margin: 0; }
    body { font-family: "Segoe UI", Arial, sans-serif; }
    #map { background: #d8e0e8; }
    .map-label { position: absolute; z-index: 500; top: 17px; left: 17px; padding: 10px 14px;
      color: #162235; background: rgba(255,255,255,.94); border-radius: 10px;
      box-shadow: 0 3px 14px #15223825; font-size: 12px; font-weight: 700; }
    .station-icon { background: transparent; border: 0; }
    .station-pin { display: block; width: 16px; height: 16px; background: var(--pin-color);
      border: 2px solid #fff; border-radius: 50% 50% 50% 0; transform: rotate(-45deg);
      box-shadow: 0 1px 5px #17203399; }
    .leaflet-popup-content-wrapper { border-radius: 10px; }
    .popup-title { margin-bottom: 4px; font-weight: 700; }
    .popup-line { font-size: 12px; color: #526174; }
  </style>
</head>
<body>
  <div id="map"></div>
  <div class="map-label">ÁREA METROPOLITANA DE MONTERREY</div>
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script>
    const stations = __STATIONS__;
    const lineColors = __LINE_COLORS__;
    const map = L.map("map").setView([25.6866, -100.3161], 12);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).addTo(map);

    const lines = [...new Set(stations.map(station => station.line))]
      .sort((a, b) => Number(a) - Number(b));
    const routeLayers = L.layerGroup().addTo(map);
    const networkLayers = [];
    const stationMarkers = new Map();

    lines.forEach(line => {
      const color = lineColors[line] || "#6b7280";
      const lineStations = stations.filter(station => station.line === line);
      const layer = L.polyline(lineStations.map(station => [station.latitude, station.longitude]), {
        color, weight: 5, opacity: .88, lineCap: "round", lineJoin: "round"
      }).addTo(map);
      networkLayers.push(layer);
    });

    const coordinateGroups = new Map();
    stations.forEach(station => {
      const key = `${station.latitude},${station.longitude}`;
      if (!coordinateGroups.has(key)) coordinateGroups.set(key, []);
      coordinateGroups.get(key).push(station);
    });
    coordinateGroups.forEach(group => {
      group.forEach((station, index) => {
        const offset = markerOffset(index, group.length);
        const marker = L.marker([station.latitude, station.longitude], {
          icon: stationIcon(station.color, offset)
        });
        marker.bindPopup(
          `<div class="popup-title">${escapeHtml(station.name)}</div>` +
          `<div class="popup-line" style="color:${station.color};font-weight:600">Línea ${station.line}</div>`
        );
        stationMarkers.set(station, { marker, offset });
        marker.addTo(map);
      });
    });

    function markerOffset(index, count) {
      return count > 1 ? (index - (count - 1) / 2) * 12 : 0;
    }

    function stationIcon(color, offset) {
      return L.divIcon({
        className: "station-icon",
        html: `<span class="station-pin" style="--pin-color:${color}"></span>`,
        iconSize: [18, 18],
        iconAnchor: [9 - offset, 9]
      });
    }

    function escapeHtml(value) {
      return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
      })[character]);
    }

    window.showRoute = function(path) {
      routeLayers.clearLayers();
      if (!path.length) return;
      const pathIndices = new Set(path.map(station => station.index));
      coordinateGroups.forEach(group => {
        const routeStations = group.filter(station => pathIndices.has(station.index));
        group.forEach(station => {
          const { marker } = stationMarkers.get(station);
          if (pathIndices.has(station.index)) marker.addTo(map);
          else map.removeLayer(marker);
        });
        routeStations.forEach((station, index) => {
          stationMarkers.get(station).marker.setIcon(
            stationIcon(station.color, markerOffset(index, routeStations.length))
          );
        });
      });
      networkLayers.forEach(layer => map.removeLayer(layer));

      const points = path.map(station => [station.latitude, station.longitude]);
      function drawLineSegment(segment) {
        if (segment.length < 2) return;
        const segmentPoints = segment.map(station => [station.latitude, station.longitude]);
        L.polyline(segmentPoints, { color: "#fff", weight: 10, opacity: .95 }).addTo(routeLayers);
        L.polyline(segmentPoints, {
          color: lineColors[segment[0].line], weight: 6, opacity: 1
        }).addTo(routeLayers);
      }
      let segment = [path[0]];
      for (let index = 1; index < path.length; index += 1) {
        if (path[index].line !== path[index - 1].line) {
          drawLineSegment(segment);
          segment = [path[index]];
        } else {
          segment.push(path[index]);
        }
      }
      drawLineSegment(segment);
      L.circleMarker(points[0], {
        radius: 12, color: "#fff", weight: 3, fillOpacity: 0, interactive: false
      }).bindPopup(`<strong>Origen:</strong> ${escapeHtml(path[0].name)}`).addTo(routeLayers);
      L.circleMarker(points[points.length - 1], {
        radius: 12, color: "#fff", weight: 3, fillOpacity: 0, interactive: false
      }).bindPopup(`<strong>Destino:</strong> ${escapeHtml(path[path.length - 1].name)}`).addTo(routeLayers);
      if (points.length === 1) map.setView(points[0], 15);
      else map.fitBounds(L.latLngBounds(points).pad(.15));
    };

    window.showFullMap = function() {
      routeLayers.clearLayers();
      coordinateGroups.forEach(group => {
        group.forEach((station, index) => {
          const { marker } = stationMarkers.get(station);
          marker.setIcon(stationIcon(station.color, markerOffset(index, group.length)));
          marker.addTo(map);
        });
      });
      networkLayers.forEach(layer => layer.addTo(map));
      map.fitBounds(bounds.pad(.12));
    };

    const bounds = L.latLngBounds(stations.map(station => [station.latitude, station.longitude]));
    map.fitBounds(bounds.pad(.12));
    window.clearRoute = window.showFullMap;
  </script>
</body>
</html>"""


class MetroWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Metro de Monterrey")
        self.resize(1280, 800)
        self.setMinimumSize(900, 600)
        self.stations = load_stations()
        self.stations_by_index = build_station_index(self.stations)

        self.map_view = QWebEngineView(self)
        self.map_view.settings().setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True
        )
        self.map_view.loadFinished.connect(self.on_map_loaded)
        self.map_view.setHtml(build_map_html(self.stations), QUrl("https://localhost/"))

        self.origin_selector = QComboBox()
        self.destination_selector = QComboBox()
        for station in self.stations:
            index = algorithm_station_index(station)
            label = f'{station["name"]} · Línea {station["line"]}'
            self.origin_selector.addItem(label, index)
            self.destination_selector.addItem(label, index)
        self.destination_selector.setCurrentIndex(self.destination_selector.count() - 1)

        self.route_button = QPushButton("Mostrar camino óptimo")
        self.route_button.setEnabled(False)
        self.route_button.clicked.connect(self.show_optimal_route)
        self.full_map_button = QPushButton("Mostrar mapa completo")
        self.full_map_button.setEnabled(False)
        self.full_map_button.clicked.connect(self.show_full_map)
        self.route_status = QLabel("Selecciona el origen y el destino.")
        self.route_status.setWordWrap(True)
        self.travel_time_label = QLabel("Tiempo estimado: —")
        self.travel_time_label.setMinimumWidth(190)

        controls = QWidget()
        controls.setObjectName("routeControls")
        controls.setStyleSheet(
            "#routeControls { background: #151f30; }"
            "QLabel { color: #e7edf5; font-size: 13px; }"
            "#travelTime { color: #7dd3fc; font-size: 16px; font-weight: 700; }"
            "QComboBox { min-width: 180px; padding: 8px; color: #e7edf5;"
            " background: #101827; border: 1px solid #314159; border-radius: 6px; }"
            "QPushButton { padding: 9px 14px; color: white; font-weight: 600;"
            " background: #2563eb; border: 0; border-radius: 6px; }"
            "QPushButton:disabled { background: #526174; }"
        )
        controls_layout = QVBoxLayout(controls)
        controls_layout.setContentsMargins(16, 12, 16, 10)
        selector_row = QHBoxLayout()
        selector_row.addWidget(QLabel("Origen:"))
        selector_row.addWidget(self.origin_selector, 1)
        selector_row.addWidget(QLabel("Destino:"))
        selector_row.addWidget(self.destination_selector, 1)
        selector_row.addWidget(self.route_button)
        selector_row.addWidget(self.full_map_button)
        controls_layout.addLayout(selector_row)
        result_row = QHBoxLayout()
        self.travel_time_label.setObjectName("travelTime")
        result_row.addWidget(self.travel_time_label)
        result_row.addWidget(self.route_status, 1)
        controls_layout.addLayout(result_row)

        central_widget = QWidget()
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(controls)
        layout.addWidget(self.map_view, 1)
        self.setCentralWidget(central_widget)

    def on_map_loaded(self, loaded: bool) -> None:
        self.route_button.setEnabled(loaded)
        self.full_map_button.setEnabled(loaded)
        if not loaded:
            self.travel_time_label.setText("Tiempo estimado: —")
            self.route_status.setText("No se pudo cargar el mapa. Revisa la conexión a Internet.")

    def show_full_map(self) -> None:
        self.map_view.page().runJavaScript("window.showFullMap()")
        self.travel_time_label.setText("Tiempo estimado: —")
        self.route_status.setText("Mapa completo: se muestran todas las estaciones y líneas.")

    def show_optimal_route(self) -> None:
        origin = int(self.origin_selector.currentData())
        destination = int(self.destination_selector.currentData())
        path = algoritmo.buscar_camino(origin, destination)
        if path is None:
            self.travel_time_label.setText("Tiempo estimado: —")
            self.route_status.setText("No existe un camino entre las estaciones seleccionadas.")
            self.map_view.page().runJavaScript("window.clearRoute()")
            return

        route = []
        route_labels = []
        for station_index in path:
            station = self.stations_by_index[station_index]
            route.append(
                {
                    "index": station_index,
                    "name": f'{station["name"]} (Línea {station["line"]})',
                    "line": station["line"],
                    "color": station["color"],
                    "latitude": station["latitude"],
                    "longitude": station["longitude"],
                }
            )
            route_labels.append(f'{station["name"]} (L{station["line"]})')

        travel_time = algoritmo.tiempo_camino(path)
        route_json = json.dumps(route, ensure_ascii=False).replace("<", "\\u003c")
        self.map_view.page().runJavaScript(f"window.showRoute({route_json})")
        self.travel_time_label.setText(f"Tiempo estimado: {travel_time} min")
        self.route_status.setText("Ruta: " + " → ".join(route_labels))


def main() -> int:
    app = QApplication(sys.argv)
    try:
        window = MetroWindow()
    except (OSError, ValueError) as error:
        QMessageBox.critical(None, "No se pudo cargar el mapa", str(error))
        return 1
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())