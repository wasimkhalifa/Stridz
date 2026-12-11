"""Localize the reference's Leaflet dependencies; map tiles remain live."""
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = {
    'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css': '/vendor/leaflet/leaflet.css',
    'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js': '/vendor/leaflet/leaflet.js',
    'https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css': '/vendor/leaflet/MarkerCluster.css',
    'https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css': '/vendor/leaflet/MarkerCluster.Default.css',
    'https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js': '/vendor/leaflet/leaflet.markercluster.js',
}

for url, local in RESOURCES.items():
    target = ROOT / local.lstrip('/')
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        target.write_bytes(urlopen(url).read())
for name in ['layers.png', 'layers-2x.png', 'marker-icon.png', 'marker-icon-2x.png', 'marker-shadow.png']:
    target = ROOT / 'vendor/leaflet/images' / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        target.write_bytes(urlopen('https://unpkg.com/leaflet@1.9.4/dist/images/' + name).read())
for target in (ROOT / 'vendor/framer').glob('*.mjs'):
    source = target.read_text(encoding='utf-8')
    for url, local in RESOURCES.items():
        source = source.replace(url, local)
    source = source.replace('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap', '/styles/map.css')
    # OpenStreetMap attribution is required when displaying its basemap.
    source = source.replace('zoomControl:!0,attributionControl:!1', 'zoomControl:!0,attributionControl:!0')
    source = source.replace('e.tileLayer(f,{maxZoom:19})', 'e.tileLayer(f,{maxZoom:19,attribution:`&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors`})')
    target.write_text(source, encoding='utf-8')
