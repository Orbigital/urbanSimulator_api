# pyrefly: ignore [missing-import]
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

def create_geojson_point(latitude: float, longitude: float):
    """
    Converts lat/long to a PostGIS geometry point.
    SRID 4326 is the standard for WGS84 (GPS coordinates).
    """
    return from_shape(Point(longitude, latitude), srid=4326)