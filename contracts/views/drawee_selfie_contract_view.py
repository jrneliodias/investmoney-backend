import boto3
from django.conf import settings
from rest_framework import generics, status, permissions
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from contracts.models import DraweeSelfieContract
from authentication.permissions import IsAdmin, IsDrawee, IsAssignor
from django.core.exceptions import ValidationError
from contracts.serializers.drawee_selfie_contract_serializer import DraweeSelfieContractSerializer
from drawee.models import Drawee
import re
from urllib.parse import urlparse
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

class DraweeSelfieContractUploadView(generics.CreateAPIView):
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
    
class DraweeSelfieContractListView(generics.ListAPIView):
    queryset = DraweeSelfieContract.objects.all()
    serializer_class = DraweeSelfieContractSerializer

    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.groups.filter(name='admin').exists():
            return DraweeSelfieContract.objects.filter(is_deleted=False)
        if user.groups.filter(name='assignor').exists():
            return DraweeSelfieContract.objects.filter(assignor__user=user).filter(is_deleted=False)
        return DraweeSelfieContract.objects.none()
    
class ExtractFileKeyView(APIView):
    def extract_file_key(self, file_url):
        parsed_url = urlparse(file_url)
        return parsed_url.path.lstrip('/')
    
class DraweeSelfieContractDownloadView(ExtractFileKeyView):
    permission_classes = (permissions.IsAuthenticated,
        IsAdmin | IsDrawee)
    
    def get(self, request, id):
        try:
            s3_file = get_object_or_404(
                DraweeSelfieContract, id=id, is_deleted=False)

            s3 = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_S3_REGION_NAME
            )

            presigned_url = s3.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': settings.AWS_STORAGE_BUCKET_NAME,
                    'Key': self.extract_file_key(s3_file.file_url)
                },
                ExpiresIn=3600
            )
            return Response({'file_url': presigned_url}, status=status.HTTP_200_OK)
        except DraweeSelfieContract.DoesNotExist:
            return Response({'error': 'File not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class DraweeSelfieContractUpdateView(generics.UpdateAPIView):
    queryset = DraweeSelfieContract.objects.all()
    serializer_class = DraweeSelfieContractSerializer
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsAssignor)
    def get_object(self):
        file_id = self.kwargs.get('id')
        return get_object_or_404(DraweeSelfieContract, id=file_id, is_deleted=False)

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)
    
class DraweeSelfieContractDeleteView(APIView):
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsAssignor)
    def delete(self, request, id):
        s3_file = get_object_or_404(DraweeSelfieContract, id=id, is_deleted=False)
        s3_file.is_deleted = True
        s3_file.save()
        return Response({'message': 'File marked as deleted successfully.'}, status=status.HTTP_200_OK)

