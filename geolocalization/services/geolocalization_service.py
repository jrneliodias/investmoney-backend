from geopy.geocoders import Nominatim
from geopy.exc import GeocoderServiceError
from math import radians, sin, cos, sqrt, atan2

class GeolocationService:
    def __init__(self, user_agent="django_app"):
        self.geolocator = Nominatim(user_agent=user_agent)

    def get_lat_long(self, address_data):
            address = self.format_address(address_data)
            if not address:
                return {"error": "Endereço inválido ou incompleto"}

            try:
                location = self.geolocator.geocode(address)
                if location:
                    return {"latitude": location.latitude, "longitude": location.longitude}
                return {"error": "Endereço não encontrado"}
            except GeocoderServiceError as e:
                return {"error": f"Erro ao acessar serviço de geolocalização: {str(e)}"}
        
    @staticmethod
    def format_address(address_data):
        parts = [
            address_data.get("street", ""),
            address_data.get("number", ""),
            address_data.get("city", ""),
            address_data.get("state", ""),
            address_data.get("country", ""),
            address_data.get("postal_code", "")
        ]
        return ", ".join(filter(None, parts))
    
    @staticmethod
    def calculate_distance(lat1, lon1, lat2, lon2):
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])

        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat / 2)**2 + cos(lat1) * cos(lat2) * sin(dlon / 2)**2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))

        radius = 6371.0
        distance = radius * c
        return round(distance, 2)

