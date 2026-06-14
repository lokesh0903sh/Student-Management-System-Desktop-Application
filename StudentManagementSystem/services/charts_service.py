"""
Charts and analytics service layer.

Phase 29: Aggregate report data with Counter and dictionary structures,
then generate Matplotlib figures for dashboard charts.
"""

from collections import Counter

from matplotlib.figure import Figure

from models.attendance import ABSENT, PRESENT
from models.marks import MarksCalculator
from services.attendance_service import get_attendance_history
from exceptions import DatabaseError
from services.marks_service import get_all_marks
from services.student_service import get_all_students

GRADE_ORDER = ["A+", "A", "B", "C", "D", "F"]
CHART_COLOR = "#2563eb"
SECONDARY_COLOR = "#dc2626"


def aggregate_course_wise_students():
    """
    Aggregate student counts per course using Counter.

    Returns:
        Dictionary mapping course name -> student count.
    """
    students = get_all_students()
    course_counter = Counter(
        student.course.strip() if student.course and student.course.strip() else "Unassigned"
        for student in students
    )
    return dict(course_counter)


def aggregate_attendance_percentage():
    """
    Aggregate attendance status counts and percentages.

    Uses Counter for frequency analysis, then converts the result into a
    dictionary with both raw counts and percentage values.

    Returns:
        Dictionary with counts and percentages for Present/Absent records.
    """
    records = get_attendance_history()
    status_counter = Counter(record.status for record in records)
    total_records = sum(status_counter.values())

    percentages = {}
    if total_records:
        for status, count in status_counter.items():
            percentages[status] = round((count / total_records) * 100, 2)
    else:
        percentages = {PRESENT: 0.0, ABSENT: 0.0}

    return {
        "counts": dict(status_counter),
        "percentages": percentages,
        "total_records": total_records,
    }


def aggregate_marks_distribution():
    """
    Aggregate marks records into grade buckets using Counter.

    Each mark record is converted to a percentage, mapped to a grade, and
    counted to build a distribution dictionary.

    Returns:
        Dictionary mapping grade -> number of mark records.
    """
    marks_records = get_all_marks()
    grade_counter = Counter()

    for record in marks_records:
        if record.max_marks:
            percentage = (record.marks / record.max_marks) * 100
        else:
            percentage = 0.0
        grade = MarksCalculator.calculate_grade(percentage)
        grade_counter[grade] += 1

    distribution = {grade: grade_counter.get(grade, 0) for grade in GRADE_ORDER}
    return distribution


def _add_empty_message(fig, message):
    ax = fig.add_subplot(111)
    ax.text(0.5, 0.5, message, ha="center", va="center", fontsize=12)
    ax.axis("off")
    return fig


def create_course_wise_students_figure():
    """
    Chart generation pipeline:
    1. Aggregate course-wise counts into a dictionary
    2. Build a Matplotlib bar chart from aggregated keys and values
    """
    try:
        course_data = aggregate_course_wise_students()
    except DatabaseError:
        raise

    fig = Figure(figsize=(8, 5))
    if not course_data:
        return _add_empty_message(fig, "No student course data available.")

    ax = fig.add_subplot(111)
    courses = list(course_data.keys())
    counts = [course_data[course] for course in courses]

    ax.bar(courses, counts, color=CHART_COLOR)
    ax.set_title("Course Wise Students")
    ax.set_xlabel("Course")
    ax.set_ylabel("Number of Students")
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    fig.tight_layout()
    return fig


def create_attendance_percentage_figure():
    """Generate a pie chart for overall attendance percentage distribution."""
    try:
        attendance_data = aggregate_attendance_percentage()
    except DatabaseError:
        raise

    fig = Figure(figsize=(8, 5))
    if attendance_data["total_records"] == 0:
        return _add_empty_message(fig, "No attendance data available.")

    ax = fig.add_subplot(111)
    labels = []
    sizes = []
    colors = []

    for status in (PRESENT, ABSENT):
        count = attendance_data["counts"].get(status, 0)
        if count:
            labels.append(f"{status}\n{attendance_data['percentages'].get(status, 0.0)}%")
            sizes.append(count)
            colors.append(CHART_COLOR if status == PRESENT else SECONDARY_COLOR)

    ax.pie(
        sizes,
        labels=labels,
        colors=colors,
        autopct="%1.1f%%",
        startangle=90,
    )
    ax.set_title("Attendance Percentage")
    fig.tight_layout()
    return fig


def create_marks_distribution_figure():
    """Generate a bar chart for marks grade distribution."""
    try:
        distribution = aggregate_marks_distribution()
    except DatabaseError:
        raise

    fig = Figure(figsize=(8, 5))
    if sum(distribution.values()) == 0:
        return _add_empty_message(fig, "No marks data available.")

    ax = fig.add_subplot(111)
    grades = GRADE_ORDER
    counts = [distribution[grade] for grade in grades]

    ax.bar(grades, counts, color=CHART_COLOR)
    ax.set_title("Marks Distribution")
    ax.set_xlabel("Grade")
    ax.set_ylabel("Number of Mark Records")
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    fig.tight_layout()
    return fig


def get_chart_analytics_summary():
    """Return aggregated summary data used by all charts."""
    return {
        "course_wise_students": aggregate_course_wise_students(),
        "attendance_percentage": aggregate_attendance_percentage(),
        "marks_distribution": aggregate_marks_distribution(),
    }
