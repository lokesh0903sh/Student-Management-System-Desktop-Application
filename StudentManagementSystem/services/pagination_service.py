"""
Pagination service layer.

Phase 43: Offset-based pagination for large result sets.
Page size is read from config.json via ConfigService.
"""

import math

from services.config_service import DEFAULT_PAGINATION_SIZE


class PaginationService:
    """
    Slices in-memory result lists into pages.

    Example:
        pagination = PaginationService(config_service)
        page = pagination.paginate(students, page=2)
        visible_rows = page["items"]
    """

    def __init__(self, config_service=None):
        self._config_service = config_service

    def get_page_size(self):
        """Return the configured page size from config.json."""
        if self._config_service is not None:
            return self._config_service.get_pagination_size()
        return DEFAULT_PAGINATION_SIZE

    def paginate(self, items, page=1, page_size=None):
        """
        Return one page of items plus navigation metadata.

        Args:
            items: Full ordered list to paginate.
            page: 1-based page number.
            page_size: Rows per page; defaults to config pagination_size.

        Returns:
            dict with keys:
                items, page, page_size, total_count, total_pages,
                has_previous, has_next, start_index, end_index
        """
        if page_size is None:
            page_size = self.get_page_size()

        page_size = max(1, int(page_size))
        total_count = len(items)
        total_pages = max(1, math.ceil(total_count / page_size)) if total_count else 1
        current_page = max(1, min(int(page), total_pages))

        start_offset = (current_page - 1) * page_size
        end_offset = start_offset + page_size
        page_items = items[start_offset:end_offset]

        if total_count == 0:
            start_index = 0
            end_index = 0
        else:
            start_index = start_offset + 1
            end_index = min(end_offset, total_count)

        return {
            "items": page_items,
            "page": current_page,
            "page_size": page_size,
            "total_count": total_count,
            "total_pages": total_pages,
            "has_previous": current_page > 1,
            "has_next": current_page < total_pages,
            "start_index": start_index,
            "end_index": end_index,
        }


def paginate(items, page=1, page_size=None):
    from services.container import get_container

    return get_container().pagination_service.paginate(
        items,
        page=page,
        page_size=page_size,
    )


def get_page_size():
    from services.container import get_container

    return get_container().pagination_service.get_page_size()
