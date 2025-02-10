import boto3
from django.conf import settings
from rest_framework import generics, status, permissions
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from contracts.models import DraweeSelfieContract
from authentication.permissions import IsAdmin, IsDrawee
from django.core.exceptions import ValidationError
from contracts.serializers.drawee_selfie_contract_serializer import DraweeSelfieContractSerializer
from drawee.models import Drawee
import re

class DraweeSelfieContractView(generics.CreateAPIView):
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)
    queryset = DraweeSelfieContract.objects.all()
    serializer_class = DraweeSelfieContractSerializer

    def create(self, request):
        file = self.request.FILES.get('file')
        if file is None:
            return Response({'error': 'File is required'}, status=status.HTTP_400_BAD_REQUEST)

        bucket_name = settings.AWS_STORAGE_BUCKET_NAME
        file_name = file.name
        drawee_id = request.data.get('drawee_id', None)
        try:
            file_key = self._create_file_object(file_name)
            drawee = Drawee.objects.get(id=drawee_id)
        except ValidationError as e:
            return Response(
                {'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST
        )
        except Drawee.DoesNotExist:
            return Response(
                {'detail': 'drawee not found.'}, status=status.HTTP_404_NOT_FOUND
            )
        
        file_url = f'https://{bucket_name}.s3.amazonaws.com/{file_key}'

        s3_file_data = {
            'file_url': file_url,
            'type': request.data.get('type'),
            'drawee': drawee.id,
            'status': request.data.get('status'),
        }
        s3_file_serializer = DraweeSelfieContractSerializer(data=s3_file_data)
        s3_file_serializer.is_valid(raise_exception=True)

        s3 = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_S3_REGION_NAME
        )
        s3.upload_fileobj(file, bucket_name, file_key)
        s3_file_serializer.save()
        return Response(s3_file_serializer.data, status=status.HTTP_201_CREATED)
    
    def _create_file_object(self, file_name):
        drawee_id = self.request.data.get('drawee_id', None)
        file_name = re.sub(r'[^\w\-_\.]', '_', file_name.strip())
        return f"drawee_selfie_uploads/{drawee_id}/{file_name}"
