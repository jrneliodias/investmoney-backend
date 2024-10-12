from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class CustomPagination(PageNumberPagination):
    page_size_query_param = 'size'
    page_query_param = 'page'
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            'content': data,
            'size': self.page.paginator.per_page,
            'totalPages': self.page.paginator.num_pages,
            'totalElements': self.page.paginator.count,
            'number': self.page.number,
            'first': self.page.number == 1,
            'last': self.page.number == self.page.paginator.num_pages,
        })
