from rest_framework.exceptions import ValidationError
import requests
from app.settings import GOOGLE_API_KEY
from rest_framework.response import Response


class GeocodingService:

    def __init__(self):
        self.base_url = "https://maps.googleapis.com/maps/api/geocode/json"
        self.api_key = GOOGLE_API_KEY

    def get_coordinates(self, address_data):

        address = self.format_address(address_data)

        params = {
            "address": address,
            "key": self.api_key
        }

        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()

            data = response.json()
            if data["status"] == "ZERO_RESULTS":
                return {"detail": "Endereço não encontrado"}

            result = data["results"][0]
            location = result["geometry"]["location"]

            location_type = result["geometry"].get("location_type", "")

            if location_type not in ["ROOFTOP", "RANGE_INTERPOLATED"]:
                raise ValidationError(
                    {"error": "Endereço muito genérico ou incorreto. Tente fornecer mais detalhes"})

            return {
                "latitude": location["lat"],
                "longitude": location["lng"],
                "endereco_formatado": result["formatted_address"]
            }
        except requests.exceptions.RequestException as e:
            return {"detail": f"Erro ao acessar o serviço de geolocalização: {str(e)}"}

    @staticmethod
    def format_address(address_data):
        invalid_fields = {
            field: type(value).__name__
            for field, value in address_data.items()
            if field in ["street", "number", "city", "state", "country", "postal_code"]
            and not isinstance(value, str)
        }

        if invalid_fields:
            raise TypeError(
                f"Address fields must be strings. Invalid fields: {invalid_fields}")

        parts = [
            address_data.get("street", ""),
            address_data.get("number", ""),
            address_data.get("city", ""),
            address_data.get("state", ""),
            address_data.get("country", ""),
            address_data.get("postal_code", "")
        ]
        return ", ".join(filter(None, parts))
