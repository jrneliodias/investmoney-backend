from rest_framework import permissions, status
from rest_framework.response import Response
from assignor.models import Assignor
from billing.models import CobexpressCharge
from rest_framework.views import APIView
from django.db.models import Count
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from assignor.models import Assignor

class CobexpressStatusSummaryView(APIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor)
    )

    def get(self, request, *args, **kwargs):
        user = request.user

        if user.is_superuser or user.groups.filter(name='admin').exists():
            cobexpress_queryset = CobexpressCharge.objects.all()

        elif user.groups.filter(name='assignor').exists():
            try:
                assignor = Assignor.objects.get(user=user)
                cobexpress_queryset = CobexpressCharge.objects.filter(
                    assignor=assignor)
            except Assignor.DoesNotExist:
                return Response({"detail": "Assignor not found for the current user."}, status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({"detail": "You do not have permission to access this resource."}, status=status.HTTP_403_FORBIDDEN)

        all_status = ['PENDING', 'PAID', 'CANCELED', 'BLOCKED', 'DOWNLOADED']

        cobexpress_count = cobexpress_queryset.count()

        cobexpress_summary = cobexpress_queryset.values(
            'status').annotate(count=Count('status'))

        status_summary = {status: 0 for status in all_status}

        for item in cobexpress_summary:
            status_summary[item['status']] = item['count']

        status_summary['total'] = cobexpress_count

        return Response(status_summary, status=status.HTTP_200_OK)