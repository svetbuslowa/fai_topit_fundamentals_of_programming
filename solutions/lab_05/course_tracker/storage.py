'''Хранилище данных - JSON и CSV.'''
import json
import tempfile
import os
from datetime import datetime, date
from pathlib import Path

from .models import Course, Student, Laboratory, Submission
from .exceptions import StorageError


class JsonStorage:
    '''JSON хранилище состояния.'''
    
    def __init__(self, path: str = 'state.json'):
        self.path = Path(path)
    
    def save(self, course: Course):
        '''Атомарное сохранение.'''
        data = {
            'students': {
                sid: {
                    'student_id': s.student_id,
                    'full_name': s.full_name,
                    'group': s.group,
                    'registered_at': s.registered_at.isoformat(),
                    'is_active': s.is_active
                }
                for sid, s in course.students.items()
            },
            'labs': {
                lid: {
                    'lab_id': l.lab_id,
                    'title': l.title,
                    'description': l.description,
                    'max_score': l.max_score,
                    'deadline': l.deadline.isoformat(),
                    'tags': list(l.tags)
                }
                for lid, l in course.labs.items()
            },
            'submissions': [
                {
                    'student_id': s.student_id,
                    'laboratory_id': s.laboratory_id,
                    'attempt': s.attempt,
                    'score': s.score,
                    'max_score': s.max_score,
                    'submitted_at': s.submitted_at.isoformat(),
                    'comment': s.comment,
                    'status': s.status
                }
                for s in course.submissions
            ]
        }
        
        try:
            fd, tmp = tempfile.mkstemp(
                dir=self.path.parent,
                suffix='.tmp',
                prefix='.ct-'
            )
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.path)
        except Exception as e:
            try:
                os.unlink(tmp)
            except:
                pass
            raise StorageError(f'Ошибка сохранения: {e}') from e
    
    def load(self, course: Course):
        '''Загрузка состояния.'''
        if not self.path.exists():
            return
        
        try:
            with open(self.path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            raise StorageError(f'Ошибка загрузки: {e}') from e
        
        for sid, sdata in data.get('students', {}).items():
            student = Student(
                student_id=sdata['student_id'],
                full_name=sdata['full_name'],
                group=sdata['group'],
                registered_at=datetime.fromisoformat(sdata['registered_at']),
                is_active=sdata['is_active']
            )
            course._students[sid] = student
        
        for lid, ldata in data.get('labs', {}).items():
            lab = Laboratory(
                lab_id=ldata['lab_id'],
                title=ldata['title'],
                description=ldata['description'],
                max_score=ldata['max_score'],
                deadline=date.fromisoformat(ldata['deadline']),
                tags=set(ldata['tags'])
            )
            course._labs[lid] = lab
        
        for sdata in data.get('submissions', []):
            submission = Submission(
                student_id=sdata['student_id'],
                laboratory_id=sdata['laboratory_id'],
                attempt=sdata['attempt'],
                score=sdata['score'],
                max_score=sdata['max_score'],
                submitted_at=datetime.fromisoformat(sdata['submitted_at']),
                comment=sdata['comment'],
                status=sdata['status']
            )
            course._submissions.append(submission)


class CsvImporter:
    '''Импорт из CSV.'''
    
    @staticmethod
    def import_students(path: str, course: Course) -> tuple[int, list[str]]:
        '''Импорт студентов.'''
        import csv
        accepted = 0
        rejected = []
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        student = Student(
                            student_id=row['student_id'],
                            full_name=row['full_name'],
                            group=row['group']
                        )
                        course.add_student(student)
                        accepted += 1
                    except Exception as e:
                        rejected.append(f'{row}: {e}')
        except Exception as e:
            raise StorageError(f'Ошибка импорта: {e}') from e
        
        return accepted, rejected
    
    @staticmethod
    def import_submissions(path: str, course: Course) -> tuple[int, list[str]]:
        '''Импорт попыток.'''
        import csv
        accepted = 0
        rejected = []
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        lab = course.get_lab(row['laboratory_id'])
                        submission = Submission(
                            student_id=row['student_id'],
                            laboratory_id=row['laboratory_id'],
                            attempt=course._next_attempt(
                                row['student_id'], 
                                row['laboratory_id']
                            ),
                            score=float(row['score']),
                            max_score=lab.max_score,
                            comment=row.get('comment', ''),
                            status=row.get('status', 'submitted')
                        )
                        course.add_submission(submission)
                        accepted += 1
                    except Exception as e:
                        rejected.append(f'{row}: {e}')
        except Exception as e:
            raise StorageError(f'Ошибка импорта: {e}') from e
        
        return accepted, rejected


class CsvExporter:
    '''Экспорт в CSV.'''
    
    @staticmethod
    def export_students(path: str, course: Course):
        '''Экспорт студентов.'''
        import csv
        with open(path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['student_id', 'full_name', 'group', 'is_active'])
            for student in course.students.values():
                writer.writerow([
                    student.student_id,
                    student.full_name,
                    student.group,
                    student.is_active
                ])
    
    @staticmethod
    def export_submissions(path: str, course: Course):
        '''Экспорт попыток.'''
        import csv
        with open(path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'student_id', 'laboratory_id', 'attempt', 
                'score', 'status', 'comment'
            ])
            for sub in course.submissions:
                writer.writerow([
                    sub.student_id,
                    sub.laboratory_id,
                    sub.attempt,
                    sub.score,
                    sub.status,
                    sub.comment
                ])
