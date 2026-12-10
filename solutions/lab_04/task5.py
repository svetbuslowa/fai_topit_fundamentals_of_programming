from abc import ABC, abstractmethod
from datetime import datetime, timedelta


class CourseEvent(ABC):
    def __init__(self, student_id: str, timestamp: datetime = None):
        self._student_id = student_id
        self._timestamp = timestamp or datetime.now()

    @property
    def student_id(self) -> str:
        return self._student_id

    @property
    def timestamp(self) -> datetime:
        return self._timestamp

    @abstractmethod
    def describe(self) -> str:
        pass


class SubmissionEvent(CourseEvent):
    def __init__(self, student_id, laboratory_id, attempt, score, timestamp=None):
        super().__init__(student_id, timestamp)
        self.laboratory_id = laboratory_id
        self.attempt = attempt
        self.score = score

    def describe(self) -> str:
        return (f"{self._student_id}: лаб. {self.laboratory_id}, "
                f"попытка {self.attempt}, балл {self.score}")


class AttendanceEvent(CourseEvent):
    def __init__(self, student_id, topic, timestamp=None):
        super().__init__(student_id, timestamp)
        self.topic = topic

    def describe(self) -> str:
        return f"{self._student_id}: занятие '{self.topic}'"


class CommentEvent(CourseEvent):
    def __init__(self, student_id, text, timestamp=None):
        super().__init__(student_id, timestamp)
        self.text = text

    def describe(self) -> str:
        return f"{self._student_id}: комментарий '{self.text}'"


class DeadlineEvent(CourseEvent):
    def __init__(self, student_id, laboratory_id, due, timestamp=None):
        super().__init__(student_id, timestamp)
        self.laboratory_id = laboratory_id
        self.due = due

    def describe(self) -> str:
        return f"{self._student_id}: дедлайн {self.laboratory_id} до {self.due}"


class CourseJournal:
    def __init__(self):
        self._events: list[CourseEvent] = []

    def add(self, event: CourseEvent) -> None:
        self._events.append(event)

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self):
        return iter(self._events)

    def __getitem__(self, idx):
        return self._events[idx]

    def __str__(self) -> str:
        return f"Журнал: {len(self._events)} событий"

    def __repr__(self) -> str:
        return f"CourseJournal(events={len(self._events)})"

    def events_for_student(self, student_id: str):
        for e in self._events:
            if e.student_id == student_id:
                yield e

    def events_by_type(self, event_type):
        for e in self._events:
            if isinstance(e, event_type):
                yield e

    def summary(self) -> dict:
        students = list({e.student_id for e in self._events})
        types = {}
        for e in self._events:
            name = type(e).__name__
            types[name] = types.get(name, 0) + 1
        return {"total": len(self._events), "students": students, "types": types}


def render_timeline(events) -> str:
    lines = []
    for e in events:
        lines.append(f"[{e.timestamp:%Y-%m-%d %H:%M}] {e.describe()}")
    return "\n".join(lines)


class ScoreView:
    def __init__(self, journal: CourseJournal):
        self._journal = journal

    def __iter__(self):
        for e in self._journal:
            if isinstance(e, SubmissionEvent):
                yield e.score


class FilteredJournalView:
    def __init__(self, journal: CourseJournal, predicate):
        self._journal = journal
        self._predicate = predicate

    def __iter__(self):
        for e in self._journal:
            if self._predicate(e):
                yield e

    def __len__(self) -> int:
        return sum(1 for _ in self)


if __name__ == "__main__":
    base = datetime(2026, 12, 1, 10, 0)
    journal = CourseJournal()
    journal.add(AttendanceEvent("anna", "Введение в Python", base))
    journal.add(SubmissionEvent("anna", "lab_01", 1, 75, base + timedelta(hours=2)))
    journal.add(CommentEvent("anna", "Нужно улучшить стиль", base + timedelta(hours=3)))
    journal.add(SubmissionEvent("anna", "lab_01", 2, 90, base + timedelta(days=1)))
    journal.add(AttendanceEvent("boris", "Введение в Python", base))
    journal.add(SubmissionEvent("boris", "lab_01", 1, 60, base + timedelta(hours=4)))
    journal.add(DeadlineEvent("boris", "lab_02", base + timedelta(days=7),
                              base + timedelta(hours=5)))
    journal.add(AttendanceEvent("daria", "Функции", base + timedelta(days=2)))
    journal.add(SubmissionEvent("daria", "lab_01", 1, 95, base + timedelta(days=2, hours=3)))
    journal.add(SubmissionEvent("daria", "lab_02", 1, 98, base + timedelta(days=5)))

    print("len:", len(journal))
    print("journal[0]:", journal[0].describe())
    print("slice [1:4]:", [e.describe() for e in journal[1:4]])
    print("str:", journal)
    print("repr:", repr(journal))

    print("\nAnna events:")
    for e in journal.events_for_student("anna"):
        print(" ", e.describe())

    print("\nSubmission events:")
    for e in journal.events_by_type(SubmissionEvent):
        print(" ", e.describe())

    print("\nTimeline:\n" + render_timeline(journal))

    print("\nScores (ScoreView):")
    sv = ScoreView(journal)
    print("  first pass:", list(sv))
    print("  second pass:", list(sv))
    scores = list(sv)
    print(f"  avg={sum(scores) / len(scores):.2f}, max={max(scores)}, min={min(scores)}")

    print("\nSummary:", journal.summary())

    def high_score(event):
        return isinstance(event, SubmissionEvent) and event.score >= 90

    view1 = FilteredJournalView(journal, high_score)
    print("\nHigh-score view (named func):", [e.describe() for e in view1])
    print("  repeat:", [e.describe() for e in view1])

    view2 = FilteredJournalView(journal, lambda e: e.student_id == "daria")
    print("Daria only (lambda):", [e.describe() for e in view2])
