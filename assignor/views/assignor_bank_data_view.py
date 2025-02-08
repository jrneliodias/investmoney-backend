from rest_framework import generics, permissions, status
from rest_framework.response import Response
from assignor.models import AssignorBankData, Assignor
from file_manager.models import AssignorS3File
from assignor.serializers.assignor_bank_data_serializer import AssignorBankDataSerializer
from authentication.permissions import IsAdmin, IsAssignor
from django.utils import timezone
from rest_framework.views import APIView


class AssignorBankDataListView(generics.ListCreateAPIView):
  permission_classes = (
    permissions.IsAuthenticated, (IsAdmin | IsAssignor)
  )
  serializer_class = AssignorBankDataSerializer

  def post(self, request):
    serializer = AssignorBankDataSerializer(data=request.data)
    if not serializer.is_valid():
      return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    try:
      assignor_id = request.data.get('assignor')
      self.change_to_pending(assignor_id)
      serializer.save()
      return Response(serializer.data, status=status.HTTP_201_CREATED)
    except Exception as e:
      return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
  
  def change_to_pending(self, assignor_id):
    assignor = Assignor.objects.get(id=assignor_id)
    files = AssignorS3File.objects.filter(assignor=assignor, status='SENT')
    for file in files:
      file.status = 'PENDING'
      file.save()
  
  def get_queryset(self):
    user = self.request.user
    if user.is_superuser or user.groups.filter(name='admin').exists():
      return AssignorBankData.objects.filter(is_deleted=False)
    if user.groups.filter(name='assignor').exists():
      return AssignorBankData.objects.filter(assignor__user=user).filter(is_deleted=False)
    return AssignorBankData.objects.none()
  
class AssignorBankDataDetailView(generics.RetrieveUpdateDestroyAPIView):
  permission_classes = (
    permissions.IsAuthenticated, (IsAdmin | IsAssignor)
  )
  serializer_class = AssignorBankDataSerializer
  queryset = AssignorBankData.objects.all()
  lookup_field = 'id'

  def get_queryset(self):
    user = self.request.user
    if user.is_superuser or user.groups.filter(name='admin').exists():
      return AssignorBankData.objects.filter(is_deleted=False)
    if user.groups.filter(name='assignor').exists():
      return AssignorBankData.objects.filter(assignor__user=user).filter(is_deleted=False)
    return AssignorBankData.objects.none()

  def delete(self, request, id):
    assignor_bank_data = AssignorBankData.objects.get(id=id)
    assignor_bank_data.is_deleted = True
    assignor_bank_data.deleted_at = timezone.now()
    assignor_bank_data.save()
    return Response({'message': 'Bank data marked as deleted successfully.'}, status=status.HTTP_200_OK)
  
class AssignorBankDataRetrieveView(APIView):
  permission_classes = (
    permissions.IsAuthenticated, (IsAdmin | IsAssignor)
  )
  serializer_class = AssignorBankDataSerializer
  def get(self, request, cnpj):
    if not cnpj:
      return Response({"detail": "Assignor CNPJ is required."}, status=status.HTTP_400_BAD_REQUEST)
    assignor_bank_data = AssignorBankData.objects.filter(assignor__cnpj=cnpj, is_deleted=False)
    if not assignor_bank_data:
      return Response({"detail": "Assignor bank data not found."}, status=status.HTTP_404_NOT_FOUND)
    serializer = AssignorBankDataSerializer(assignor_bank_data, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)