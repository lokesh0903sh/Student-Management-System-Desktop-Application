"""
Marks entity model and grade calculation.

Phase 17: Represents subject-wise marks and summary calculations.
"""

DEFAULT_MAX_MARKS = 100


class Mark:
    """Represents marks for one student in one subject."""

    def __init__(
        self,
        student_db_id,
        student_id,
        student_name,
        subject,
        marks,
        max_marks=DEFAULT_MAX_MARKS,
        id=None,
    ):
        self.id = id
        self.student_db_id = student_db_id
        self.student_id = student_id
        self.student_name = student_name
        self.subject = subject
        self.marks = float(marks)
        self.max_marks = max_marks

    def __repr__(self):
        return (
            f"Mark(id={self.id!r}, student_id={self.student_id!r}, "
            f"subject={self.subject!r}, marks={self.marks!r})"
        )

    def to_dict(self):
        return {
            "id": self.id,
            "student_db_id": self.student_db_id,
            "student_id": self.student_id,
            "student_name": self.student_name,
            "subject": self.subject,
            "marks": self.marks,
            "max_marks": self.max_marks,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            student_db_id=data.get("student_db_id"),
            student_id=data.get("student_id", ""),
            student_name=data.get("student_name", ""),
            subject=data.get("subject", ""),
            marks=data.get("marks", 0),
            max_marks=data.get("max_marks", DEFAULT_MAX_MARKS),
        )


class MarksCalculator:
    """Calculates total, percentage, and grade from mark records."""

    @staticmethod
    def calculate_grade(percentage):
        """Convert percentage into a letter grade."""
        if percentage >= 90:
            return "A+"
        if percentage >= 80:
            return "A"
        if percentage >= 70:
            return "B"
        if percentage >= 60:
            return "C"
        if percentage >= 50:
            return "D"
        return "F"

    @staticmethod
    def calculate_summary(mark_records):
        """
        Aggregate marks for total, percentage, and grade.

        Args:
            mark_records: List of Mark instances for one student.

        Returns:
            Dictionary with total, max_total, percentage, and grade.
        """
        total = sum(record.marks for record in mark_records)
        max_total = sum(record.max_marks for record in mark_records)
        percentage = round((total / max_total) * 100, 2) if max_total else 0.0
        grade = MarksCalculator.calculate_grade(percentage)

        return {
            "total": total,
            "max_total": max_total,
            "percentage": percentage,
            "grade": grade,
        }
