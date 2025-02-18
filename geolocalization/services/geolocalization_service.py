from geopy.geocoders import Nominatim
from geopy.exc import GeocoderServiceError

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

