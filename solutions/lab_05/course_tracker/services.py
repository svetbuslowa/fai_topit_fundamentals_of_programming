'''Сервисный слой - бизнес-логика.'''
from contextlib import contextmanager
from collections import deque
import sys
import tracemalloc

from .models import Course, Student, Laboratory, Submission
from .storage import JsonStorage, CsvImporter, CsvExporter
from .exceptions import CourseTrackerError, TransactionError


class CourseService:
    '''Сервис для работы с курсом.'''
    
    def __init__(self, storage_path: str = 'state.json'):
        self.course = Course()
        self.storage = JsonStorage(storage_path)
        self._undo_stack: deque = deque(maxlen=50)
        self._snapshots: deque = deque(maxlen=50)
        
        tracemalloc.start()
        self.storage.load(self.course)
    
    @contextmanager
    def _modifying(self):
        '''Контекстный менеджер для транзакций.'''
        snapshot = self.course.create_snapshot()
        try:
            yield
        except Exception:
            self.course.restore_snapshot(snapshot)
            raise
        else:
            self._undo_stack.append(snapshot)
    
    def add_student(self, student_id: str, full_name: str, group: str):
        '''Добавить студента.'''
        with self._modifying():
            student = Student(student_id, full_name, group)
            self.course.add_student(student)
    
    def deactivate_student(self, student_id: str):
        '''Деактивировать студента.'''
        with self._modifying():
            self.course.deactivate_student(student_id)
    
    def activate_student(self, student_id: str):
        '''Активировать студента.'''
        with self._modifying():
            self.course.activate_student(student_id)
    
    def add_lab(self, lab_id: str, title: str, description: str, 
                max_score: float, deadline: str, tags: list[str] = None):
        '''Добавить лабораторную работу.'''
        from datetime import date
        with self._modifying():
            lab = Laboratory(
                lab_id=lab_id,
                title=title,
                description=description,
                max_score=max_score,
                deadline=date.fromisoformat(deadline),
                tags=set(tags) if tags else set()
            )
            self.course.add_lab(lab)
    
    def submit(self, student_id: str, lab_id: str, score: float, comment: str = ''):
        '''Создать попытку сдачи.'''
        with self._modifying():
            lab = self.course.get_lab(lab_id)
            attempt = self.course._next_attempt(student_id, lab_id)
            submission = Submission(
                student_id=student_id,
                laboratory_id=lab_id,
                attempt=attempt,
                score=score,
                max_score=lab.max_score,
                comment=comment
            )
            self.course.add_submission(submission)
            return attempt
    
    def accept_submission(self, student_id: str, lab_id: str, attempt: int):
        '''Принять попытку.'''
        with self._modifying():
            self.course.accept_submission(student_id, lab_id, attempt)
    
    def reject_submission(self, student_id: str, lab_id: str, 
                         attempt: int, reason: str):
        '''Отклонить попытку.'''
        with self._modifying():
            self.course.reject_submission(student_id, lab_id, attempt, reason)
    
    def import_students(self, path: str) -> tuple[int, list[str]]:
        '''Импорт студентов.'''
        with self._modifying():
            return CsvImporter.import_students(path, self.course)
    
    def import_submissions(self, path: str) -> tuple[int, list[str]]:
        '''Импорт попыток.'''
        with self._modifying():
            return CsvImporter.import_submissions(path, self.course)
    
    def export_json(self, path: str):
        '''Экспорт в JSON.'''
        from pathlib import Path
        # Создаём временный storage с правильным путём
        temp_storage = JsonStorage(path)
        temp_storage.save(self.course)
    
    def export_csv(self, path: str):
        '''Экспорт в CSV.'''
        CsvExporter.export_students(path.replace('.csv', '_students.csv'), self.course)
        CsvExporter.export_submissions(path.replace('.csv', '_submissions.csv'), self.course)
    
    def save(self):
        '''Сохранить состояние.'''
        self.storage.save(self.course)
    
    def create_snapshot(self):
        '''Создать снимок.'''
        self._snapshots.append(self.course.create_snapshot())
    
    def restore_snapshot(self):
        '''Восстановить снимок.'''
        if not self._snapshots:
            raise TransactionError('Нет снимков для восстановления')
        snapshot = self._snapshots.pop()
        self.course.restore_snapshot(snapshot)
    
    def undo(self):
        '''Отменить последнее изменение.'''
        if not self._undo_stack:
            raise TransactionError('Нечего отменять')
        snapshot = self._undo_stack.pop()
        self.course.restore_snapshot(snapshot)
    
    def _group_report_lines(self):
        '''Генератор строк отчёта по группе.'''
        for student, avg in self.course.ranking():
            yield f'{student.student_id}  {student.full_name}  avg={avg:.2f}'
    
    def report_group(self) -> str:
        '''Отчёт по группе.'''
        return '\n'.join(self._group_report_lines()) or 'нет данных'
    
    def memory_profile(self) -> str:
        '''Сравнение памяти списка и генератора.'''
        as_list = list(self._group_report_lines())
        as_gen = self._group_report_lines()
        
        return '\n'.join([
            f'list:      {sys.getsizeof(as_list):>6} байт ({len(as_list)} строк)',
            f'generator: {sys.getsizeof(as_gen):>6} байт',
        ])
    
    def memory_info(self) -> str:
        '''Информация о памяти.'''
        current, peak = tracemalloc.get_traced_memory()
        return '\n'.join([
            f'Студенты: {len(self.course.students)}',
            f'Работы: {len(self.course.labs)}',
            f'Попытки: {len(self.course.submissions)}',
            f'Текущая память: {current / 1024:.2f} KB',
            f'Пиковая память: {peak / 1024:.2f} KB',
        ])
