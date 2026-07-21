"""Pagination for habit lists."""

from rest_framework.pagination import LimitOffsetPagination


class HabitLimitOffsetPagination(LimitOffsetPagination):
    """Return five habits by default and support limit/offset."""

    default_limit = 5
    max_limit = 50
    limit_query_param = "limit"
    offset_query_param = "offset"
