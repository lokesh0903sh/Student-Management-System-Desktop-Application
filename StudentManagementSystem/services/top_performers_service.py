"""
Top performers service layer.

Phase 25: Rank students by highest percentage using a heap-based priority queue.
Uses heapq to efficiently extract top-k performers without full sorting.
"""

import heapq

from models.marks import MarksCalculator
from exceptions import DatabaseError
from services.marks_service import marks_cache, refresh_marks_cache
from services.student_service import get_all_students


def _collect_student_rankings():
    """
    Build percentage rankings for every student who has marks records.

    Returns:
        List of ranking dictionaries with student and marks summary fields.
    """
    if not marks_cache:
        refresh_marks_cache()

    students_by_id = {student.student_id: student for student in get_all_students()}
    rankings = []

    for student_id, mark_records in marks_cache.items():
        if not mark_records:
            continue

        summary = MarksCalculator.calculate_summary(mark_records)
        if summary["max_total"] <= 0:
            continue

        student = students_by_id.get(student_id)
        rankings.append(
            {
                "student_id": student_id,
                "name": student.name if student else mark_records[0].student_name,
                "course": student.course if student else "",
                "percentage": summary["percentage"],
                "grade": summary["grade"],
                "total": summary["total"],
                "max_total": summary["max_total"],
            }
        )

    return rankings


def _rank_top_n_with_heap(rankings, limit):
    """
    Extract the top N students using a size-k min-heap priority queue.

    Ranking algorithm:
    - Push candidates into a min-heap capped at `limit` entries.
    - The heap root always holds the lowest percentage among the current top-k.
    - A better candidate replaces the root via heapreplace().

    Time complexity: O(n log k) where n = students and k = limit.
    This is more efficient than sorting all students O(n log n) when k << n.

    Args:
        rankings: List of student ranking dictionaries.
        limit: Maximum number of top performers to return.

    Returns:
        List of top ranking dictionaries sorted by percentage descending.
    """
    if limit <= 0:
        return []

    heap = []

    for entry in rankings:
        priority = (entry["percentage"], entry["student_id"], entry)

        if len(heap) < limit:
            heapq.heappush(heap, priority)
            continue

        if priority > heap[0]:
            heapq.heapreplace(heap, priority)

    ranked = [item[2] for item in heap]
    ranked.sort(key=lambda item: (-item["percentage"], item["student_id"]))
    return ranked


def get_top_performers(limit):
    """
    Return the top-performing students ranked by highest percentage.

    Args:
        limit: Number of students to return (e.g. 5 or 10).

    Raises:
        DatabaseError: If ranking data cannot be loaded.
    """
    try:
        rankings = _collect_student_rankings()
    except Exception as error:
        raise DatabaseError("Unable to rank top performers.") from error

    return _rank_top_n_with_heap(rankings, limit)


def get_top_5_students():
    """Return the top 5 students by percentage using heap ranking."""
    return get_top_performers(5)


def get_top_10_students():
    """Return the top 10 students by percentage using heap ranking."""
    return get_top_performers(10)


def get_highest_percentage():
    """
    Return the single student with the highest percentage.

    Uses a heap of size 1 for O(n log 1) ~= O(n) selection of the maximum.
    """
    top_performers = get_top_performers(1)
    return top_performers[0] if top_performers else None
