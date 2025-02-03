import boto3
from django.conf import settings
from rest_framework import generics, status, permissions
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from assignor.models import Assignor
from assignor.serializers.assignor_serializer import AssignorDetailSerializer
from file_manager.models import AssignorS3File
from file_manager.serializers import AssignorS3FileSerializer, AssignorS3FileUpdateSerializer
from rest_framework.views import APIView
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from drawee.models import Drawee
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from django.core.exceptions import ValidationError, FieldError
from django.db import DatabaseError
from drf_yasg.utils import swagger_auto_schema
from file_manager.schemas import drawee_files_download_response_schema
from utils.pagination import CustomPagination
import re
from urllib.parse import urlparse


class AssignorFileUploadView(generics.CreateAPIView):
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsAssignor)

    queryset = AssignorS3File.objects.all()
    serializer_class = AssignorS3FileSerializer

    def create(self, request):
        file = self.request.FILES.get('file')
        if file is None:
            return Response({'error': 'File is required'}, status=status.HTTP_400_BAD_REQUEST)

        bucket_name = settings.AWS_STORAGE_BUCKET_NAME
        file_name = file.name
        assignor_cnpj = request.data.get('assignor_cnpj', None)

        try:
            file_key = self._create_file_object(file_name)
            assignor = Assignor.objects.get(cnpj=assignor_cnpj)
        except ValidationError as e:
            return Response(
                {'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST
            )
        except Assignor.DoesNotExist:
            return Response(
                {'detail': 'Assignor not found.'}, status=status.HTTP_404_NOT_FOUND
            )

        file_url = f'https://{bucket_name}.s3.amazonaws.com/{file_key}'

        s3_file_data = {
            'file_name': file.name,
            'file_url': file_url,
            'type': request.data.get('type'),
            'category': request.data.get('category'),
            'assignor': assignor.id,
        }

        s3_file_serializer = AssignorS3FileSerializer(data=s3_file_data)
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
        file_category = self.request.data.get('category', None)
        assignor_cnpj = self.request.data.get('assignor_cnpj', None)
        file_name = re.sub(r'[^\w\-_\.]', '_', file_name.strip())

        return f"assignor_uploads/{assignor_cnpj}/{file_category}/{file_name}"


class FileListView(generics.ListAPIView):
    """
    Admin: List all files in database. 
    Assignor: List all files related to assignor in database.
    """
    pagination_class = CustomPagination
    queryset = AssignorS3File.objects.all()
    serializer_class = AssignorS3FileSerializer

    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.groups.filter(name='admin').exists():
            return AssignorS3File.objects.filter(is_deleted=False)
        if user.groups.filter(name='assignor').exists():
            return AssignorS3File.objects.filter(assignor__user=user).filter(is_deleted=False)
        return AssignorS3File.objects.none()


class ExtractFileKeyView(APIView):

    def extract_file_key(self, file_url):
        # Parse the URL
        parsed_url = urlparse(file_url)

        # Extract the path and remove the leading '/'
        return parsed_url.path.lstrip('/')


class FileDownloadView(ExtractFileKeyView):
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    def get(self, request, id):
        try:
            s3_file = get_object_or_404(
                AssignorS3File, id=id, is_deleted=False)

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
        except AssignorS3File.DoesNotExist:
            return Response({'error': 'File not found'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AssignorFilesDownloadView(ExtractFileKeyView, generics.ListAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        IsAdmin | IsAssignor
    )
    pagination_class = CustomPagination
    serializer_class = AssignorS3FileSerializer

    def get_queryset(self):
        assignor_cnpj = self.kwargs.get('assignor_cnpj')
        category = self.request.query_params.get('category')

        query = AssignorS3File.objects.filter(
            assignor__cnpj=assignor_cnpj,
            is_deleted=False
        )

        if category:
            query = query.filter(category=category)

        return query

    def list(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            assignor = get_object_or_404(
                Assignor, cnpj=self.kwargs.get('assignor_cnpj'))

            s3 = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_S3_REGION_NAME
            )

            # Get page from paginator or full queryset if pagination is disabled
            page = self.paginate_queryset(queryset)
            if page is not None:
                queryset = page

            files_data = []
            for s3_file in queryset:
                presigned_url = s3.generate_presigned_url(
                    'get_object',
                    Params={
                        'Bucket': settings.AWS_STORAGE_BUCKET_NAME,
                        'Key': self.extract_file_key(s3_file.file_url)
                    },
                    ExpiresIn=3600
                )
                file_data = self.get_serializer(s3_file).data
                file_data['download_url'] = presigned_url
                files_data.append(file_data)

            response_data = {
                'assignor': AssignorDetailSerializer(assignor).data,
                'files': files_data
            }

            if page is not None:
                return self.get_paginated_response(response_data)
            return Response(response_data)

        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AssignorFileUpdateView(generics.UpdateAPIView):
    queryset = AssignorS3File.objects.all()
    serializer_class = AssignorS3FileUpdateSerializer
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsAssignor)

    def get_object(self):

        file_id = self.kwargs.get('id')
        return get_object_or_404(AssignorS3File, id=file_id, is_deleted=False)

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)


class AssignorFileDeleteView(APIView):
    """
    Soft-delete a file by its ID.
    """
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsAssignor
                          )

    def delete(self, request, id):
        # Retrieve the file object
        s3_file = get_object_or_404(AssignorS3File, id=id, is_deleted=False)

        # Mark as deleted
        s3_file.is_deleted = True
        s3_file.save()

        return Response({'message': 'File marked as deleted successfully.'}, status=status.HTTP_200_OK)
