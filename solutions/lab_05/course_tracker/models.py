'''Модели предметной области.'''
from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Iterator
import copy

from .exceptions import ValidationError, NotFoundError, DuplicateError


@dataclass
class Student:
    '''Модель студента.'''
    student_id: str
    full_name: str
    group: str
    registered_at: datetime = field(default_factory=datetime.now)
    is_active: bool = True
    
    def __post_init__(self):
        self.validate()
    
    def validate(self):
        '''Проверка инвариантов.'''
        if not self.student_id or not self.student_id.strip():
            raise ValidationError('ID студента не может быть пустым')
        if ' ' in self.student_id:
            raise ValidationError('ID студента не может содержать пробелы')
        if not self.full_name or not self.full_name.strip():
            raise ValidationError('Имя студента не может быть пустым')
        if not self.group or not self.group.strip():
            raise ValidationError('Группа не может быть пустой')


@dataclass
class Laboratory:
    '''Модель лабораторной работы.'''
    lab_id: str
    title: str
    description: str
    max_score: float
    deadline: date
    tags: set = field(default_factory=set)
    
    def __post_init__(self):
        if isinstance(self.tags, list):
            self.tags = set(self.tags)
        self.validate()
    
    def validate(self):
        '''Проверка инвариантов.'''
        if not self.lab_id or not self.lab_id.strip():
            raise ValidationError('ID работы не может быть пустым')
        if not self.title or not self.title.strip():
            raise ValidationError('Название работы не может быть пустым')
        if self.max_score <= 0:
            raise ValidationError('Максимальный балл должен быть положительным')


@dataclass
class Submission:
    '''Модель попытки сдачи.'''
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    max_score: float
    submitted_at: datetime = field(default_factory=datetime.now)
    comment: str = ''
    status: str = 'submitted'  # submitted, accepted, rejected
    
    def __post_init__(self):
        self.validate()
    
    def validate(self):
        '''Проверка инвариантов.'''
        if not self.student_id:
            raise ValidationError('ID студента не может быть пустым')
        if not self.laboratory_id:
            raise ValidationError('ID работы не может быть пустым')
        if self.attempt <= 0:
            raise ValidationError('Номер попытки должен быть положительным')
        if self.score < 0 or self.score > self.max_score:
            raise ValidationError(
                f'Балл должен быть в диапазоне [0, {self.max_score}]'
            )
        if self.status not in ('submitted', 'accepted', 'rejected'):
            raise ValidationError(f'Неизвестный статус: {self.status}')


class Course:
    '''Учебный курс - агрегат.'''
    
    def __init__(self):
        self._students: dict[str, Student] = {}
        self._labs: dict[str, Laboratory] = {}
        self._submissions: list[Submission] = []
    
    @property
    def students(self) -> dict[str, Student]:
        return self._students
    
    @property
    def labs(self) -> dict[str, Laboratory]:
        return self._labs
    
    @property
    def submissions(self) -> list[Submission]:
        return self._submissions
    
    def __iter__(self) -> Iterator[Student]:
        '''Итератор по копии студентов.'''
        return iter(list(self._students.values()))
    
    def __len__(self) -> int:
        return len(self._students)
    
    def __contains__(self, student_id: str) -> bool:
        return student_id in self._students
    
    def add_student(self, student: Student):
        '''Добавить студента.'''
        if student.student_id in self._students:
            raise DuplicateError(f'Студент {student.student_id} уже зарегистрирован')
        self._students[student.student_id] = student
    
    def get_student(self, student_id: str) -> Student:
        '''Получить студента.'''
        if student_id not in self._students:
            raise NotFoundError(f'Студент {student_id} не найден')
        return self._students[student_id]
    
    def deactivate_student(self, student_id: str):
        '''Деактивировать студента.'''
        student = self.get_student(student_id)
        student.is_active = False
    
    def activate_student(self, student_id: str):
        '''Активировать студента.'''
        student = self.get_student(student_id)
        student.is_active = True
    
    def list_students(self, sort_by: str = 'name') -> list[Student]:
        '''Список студентов с сортировкой.'''
        students = list(self._students.values())
        if sort_by == 'name':
            students.sort(key=lambda s: s.full_name.lower())
        elif sort_by == 'group':
            students.sort(key=lambda s: (s.group, s.full_name.lower()))
        elif sort_by == 'id':
            students.sort(key=lambda s: s.student_id)
        return students
    
    def search_students(self, query: str) -> list[Student]:
        '''Поиск студентов по ФИО.'''
        query_lower = query.lower()
        return [
            s for s in self._students.values()
            if query_lower in s.full_name.lower()
        ]
    
    def add_lab(self, lab: Laboratory):
        '''Добавить лабораторную работу.'''
        if lab.lab_id in self._labs:
            raise DuplicateError(f'Работа {lab.lab_id} уже существует')
        self._labs[lab.lab_id] = lab
    
    def get_lab(self, lab_id: str) -> Laboratory:
        '''Получить лабораторную работу.'''
        if lab_id not in self._labs:
            raise NotFoundError(f'Работа {lab_id} не найдена')
        return self._labs[lab_id]
    
    def search_labs(self, query: str) -> list[Laboratory]:
        '''Поиск работ по названию, описанию и тегам.'''
        query_lower = query.lower()
        results = []
        for lab in self._labs.values():
            if (query_lower in lab.title.lower() or
                query_lower in lab.description.lower() or
                any(query_lower in tag.lower() for tag in lab.tags)):
                results.append(lab)
        return results
    
    def _next_attempt(self, student_id: str, lab_id: str) -> int:
        '''Следующий номер попытки.'''
        attempts = [
            s.attempt for s in self._submissions
            if s.student_id == student_id and s.laboratory_id == lab_id
        ]
        return max(attempts, default=0) + 1
    
    def add_submission(self, submission: Submission):
        '''Добавить попытку сдачи.'''
        if submission.student_id not in self._students:
            raise NotFoundError(f'Студент {submission.student_id} не найден')
        if submission.laboratory_id not in self._labs:
            raise NotFoundError(f'Работа {submission.laboratory_id} не найдена')
        
        student = self.get_student(submission.student_id)
        if not student.is_active:
            raise ValidationError('Деактивированный студент не может сдавать работы')
        
        self._submissions.append(submission)
    
    def accept_submission(self, student_id: str, lab_id: str, attempt: int):
        '''Принять попытку.'''
        for sub in self._submissions:
            if (sub.student_id == student_id and 
                sub.laboratory_id == lab_id and 
                sub.attempt == attempt):
                sub.status = 'accepted'
                return
        raise NotFoundError('Попытка не найдена')
    
    def reject_submission(self, student_id: str, lab_id: str, attempt: int, reason: str):
        '''Отклонить попытку.'''
        for sub in self._submissions:
            if (sub.student_id == student_id and 
                sub.laboratory_id == lab_id and 
                sub.attempt == attempt):
                sub.status = 'rejected'
                sub.comment = reason
                return
        raise NotFoundError('Попытка не найдена')
    
    def best_score(self, student_id: str, lab_id: str) -> float:
        '''Лучший результат по работе.'''
        scores = [
            s.score for s in self._submissions
            if s.student_id == student_id and s.laboratory_id == lab_id
        ]
        return max(scores) if scores else 0.0
    
    def average_score(self, student_id: str) -> float:
        '''Средний результат студента.'''
        scores = [
            s.score for s in self._submissions
            if s.student_id == student_id and s.status == 'accepted'
        ]
        return sum(scores) / len(scores) if scores else 0.0
    
    def missing_labs(self, student_id: str) -> list[Laboratory]:
        '''Несданные работы.'''
        done = {
            s.laboratory_id for s in self._submissions
            if s.student_id == student_id and s.status == 'accepted'
        }
        return [lab for lab in self._labs.values() if lab.lab_id not in done]
    
    def ranking(self) -> list[tuple[Student, float]]:
        '''Рейтинг студентов.'''
        ranked = []
        for student in self._students.values():
            if not student.is_active:
                continue
            avg = self.average_score(student.student_id)
            ranked.append((student, avg))
        
        ranked.sort(key=lambda x: (-x[1], x[0].full_name.lower()))
        return ranked
    
    def create_snapshot(self) -> tuple:
        '''Создать снимок состояния.'''
        return (
            copy.deepcopy(self._students),
            copy.deepcopy(self._labs),
            copy.deepcopy(self._submissions)
        )
    
    def restore_snapshot(self, snapshot: tuple):
        '''Восстановить снимок.'''
        self._students, self._labs, self._submissions = snapshot
