from rest_framework import status
from rest_framework.response import Response
from utils.constants.list_of_states import STATES
from utils.constants.document_types import DOCUMENT_TYPES, DOCUMENT_UPLOAD_TYPES
from utils.constants.issuing_institutions import ISSUING_INSTITUTIONS
from utils.constants.list_of_countries import COUNTRIES
from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from drawee.schemas import constants_response_schema, example_constants_response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi


class ConstantsListView(APIView):
    """
    API view to return all constants (STATES, DOCUMENT_TYPES, ISSUING_INSTITUTIONS, COUNTRIES)
    as a list of objects with label and value.
    """

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description="A list of constants including states, document types, issuing institutions, and countries.",
            schema=constants_response_schema,
            examples={
                'application/json': example_constants_response
            }
        )}
    )
    def get(self, request, *args, **kwargs):
        constants_data = {
            'states': self.format_constant(STATES),
            'document_types': self.format_constant(DOCUMENT_TYPES),
            'issuing_institutions': self.format_constant(ISSUING_INSTITUTIONS),
            'countries': self.format_constant(COUNTRIES),
            'document_upload_types': self.format_constant(DOCUMENT_UPLOAD_TYPES)
        }

        return Response(constants_data, status=status.HTTP_200_OK)

    def format_constant(self, constant):
        """
        Helper method to format each constant as an object with label and value.
        """

        return [{'label': label, 'value': value} for value, label in constant]
