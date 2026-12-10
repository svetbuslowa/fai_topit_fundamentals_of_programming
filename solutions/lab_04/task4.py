from dataclasses import dataclass


@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self):
        if not self.student_id or not self.laboratory_id:
            raise ValueError("Идентификаторы не могут быть пустыми")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным")
        if not (0 <= self.score <= 100):
            raise ValueError("Результат должен быть от 0 до 100")

    def __eq__(self, other):
        if not isinstance(other, Submission):
            return False
        return (self.student_id, self.laboratory_id, self.attempt,
                self.score, self.comment) == (other.student_id, other.laboratory_id,
                                              other.attempt, other.score, other.comment)

    def __lt__(self, other):
        return (self.attempt, self.score) < (other.attempt, other.score)


class Student:
    def __init__(self, student_id: str, name: str):
        if not Student.is_valid_id(student_id):
            raise ValueError("Некорректный идентификатор")
        self._student_id = student_id
        self._name = name
        self._submissions: list[Submission] = []

    @staticmethod
    def is_valid_id(student_id: str) -> bool:
        return bool(student_id) and all(
            c.isalnum() or c == "_" for c in student_id
        )

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        return cls(student_id, full_name)

    def add_submission(self, submission: Submission) -> None:
        if submission.student_id != self._student_id:
            raise ValueError("Идентификатор студента не совпадает")
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple:
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        if not self._submissions:
            return 0.0
        return sum(s.score for s in self._submissions) / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float:
        scores = [s.score for s in self._submissions
                  if s.laboratory_id == laboratory_id]
        return max(scores) if scores else 0.0

    def __len__(self) -> int:
        return len(self._submissions)

    def __iter__(self):
        return iter(self._submissions)

    def __str__(self) -> str:
        return f"{self._name} ({self._student_id}): {len(self._submissions)} попыток"

    def __repr__(self) -> str:
        return f"Student({self._student_id!r}, {self._name!r})"


class Course:
    def __init__(self):
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        self._students[student._student_id] = student

    def get_student(self, student_id: str) -> Student:
        return self._students[student_id]

    def submit(self, submission: Submission) -> None:
        self._students[submission.student_id].add_submission(submission)

    def top_students(self, limit: int = 3) -> list:
        return sorted(self._students.values(),
                      key=lambda s: s.average_score, reverse=True)[:limit]

    def __contains__(self, student_id: str) -> bool:
        return student_id in self._students

    def __len__(self) -> int:
        return len(self._students)

    def __iter__(self):
        return iter(self._students.values())


if __name__ == "__main__":
    course = Course()
    anna = Student.from_full_name("anna_01", "Анна Иванова")
    boris = Student("boris_02", "Борис Петров")
    daria = Student("daria_03", "Дарья Сидорова")
    course.add_student(anna)
    course.add_student(boris)
    course.add_student(daria)

    course.submit(Submission("anna_01", "lab_01", 1, 75))
    course.submit(Submission("anna_01", "lab_01", 2, 90))
    course.submit(Submission("anna_01", "lab_02", 1, 85))
    course.submit(Submission("boris_02", "lab_01", 1, 60))
    course.submit(Submission("daria_03", "lab_01", 1, 95))
    course.submit(Submission("daria_03", "lab_02", 1, 98))

    print("len(course):", len(course))
    print("'anna_01' in course:", "anna_01" in course)
    print("Anna:", anna)
    print("Anna repr:", repr(anna))
    print("Anna avg:", anna.average_score)
    print("Anna best lab_01:", anna.best_score("lab_01"))
    print("Anna submissions count:", len(anna))
    print("Anna iter:", [s.score for s in anna])
    print("Top students:", [str(s) for s in course.top_students(2)])

    s1 = Submission("anna_01", "lab_01", 1, 75)
    s2 = Submission("anna_01", "lab_01", 1, 75)
    s3 = Submission("anna_01", "lab_01", 2, 90)
    print("s1 == s2:", s1 == s2)
    print("sorted:", sorted([s3, s1]))

    try:
        Submission("", "lab_01", 1, 50)
    except ValueError as e:
        print("empty id:", e)
    try:
        Submission("x", "lab_01", 0, 50)
    except ValueError as e:
        print("bad attempt:", e)
    try:
        Submission("x", "lab_01", 1, 150)
    except ValueError as e:
        print("bad score:", e)
