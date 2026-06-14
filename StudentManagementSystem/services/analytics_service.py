"""
Dashboard analytics service.

Phase 19: Aggregated statistics for the dashboard using Counter-based analysis.
Phase 33: Optimized analytics via performance_service cached Counter snapshots.
UI screens must call these functions — never SQL directly.
"""

from datetime import date

from exceptions import DatabaseError
from services.performance_service import get_optimized_dashboard_analytics


def get_dashboard_analytics(report_date=None):
    """
    Build dashboard analytics using Counter for frequency analysis.

    Args:
        report_date: Attendance date in YYYY-MM-DD format. Defaults to today.

    Returns:
        Dictionary with aggregated dashboard metrics.

    Raises:
        DatabaseError: If underlying service/database calls fail.
    """
    if report_date is None:
        report_date = date.today().isoformat()

    try:
        return get_optimized_dashboard_analytics(report_date)
    except DatabaseError:
        raise
