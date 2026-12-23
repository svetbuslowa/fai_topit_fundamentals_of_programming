'''Тесты сервиса.'''
import pytest
from course_tracker.services import CourseService
from course_tracker.exceptions import DuplicateError, NotFoundError, ValidationError


def test_duplicate_student_rejected():
    '''Отклонение дубликата студента.'''
    service = CourseService(storage_path=':memory:')
    service.add_student('s001', 'Анна', 'P3120')
    
    with pytest.raises(DuplicateError):
        service.add_student('s001', 'Дубль', 'P3120')


def test_best_score_calculation():
    '''Расчёт лучшего балла.'''
    service = CourseService(storage_path=':memory:')
    service.add_student('s001', 'Анна', 'P3120')
    service.add_lab('lab_01', 'Тест', 'Описание', 100.0, '2026-12-31')
    
    service.submit('s001', 'lab_01', 50.0)
    service.submit('s001', 'lab_01', 87.5)
    service.submit('s001', 'lab_01', 65.0)
    
    assert service.course.best_score('s001', 'lab_01') == 87.5


def test_average_score_calculation():
    '''Расчёт среднего балла.'''
    service = CourseService(storage_path=':memory:')
    service.add_student('s001', 'Анна', 'P3120')
    service.add_lab('lab_01', 'Тест', 'Описание', 100.0, '2026-12-31')
    
    service.submit('s001', 'lab_01', 80.0)
    service.accept_submission('s001', 'lab_01', 1)
    
    service.submit('s001', 'lab_01', 100.0)
    service.accept_submission('s001', 'lab_01', 2)
    
    assert service.course.average_score('s001') == pytest.approx(90.0)


def test_missing_labs_identified():
    '''Определение несданных работ.'''
    service = CourseService(storage_path=':memory:')
    service.add_student('s001', 'Анна', 'P3120')
    service.add_lab('lab_01', 'Тест 1', 'Описание', 100.0, '2026-12-31')
    service.add_lab('lab_02', 'Тест 2', 'Описание', 100.0, '2026-12-31')
    
    service.submit('s001', 'lab_01', 80.0)
    service.accept_submission('s001', 'lab_01', 1)
    
    missing = service.course.missing_labs('s001')
    assert len(missing) == 1
    assert missing[0].lab_id == 'lab_02'


def test_undo_restores_state():
    '''Отмена восстанавливает состояние.'''
    service = CourseService(storage_path=':memory:')
    service.add_student('s001', 'Анна', 'P3120')
    
    service.add_student('s002', 'Иван', 'P3120')
    assert len(service.course.students) == 2
    
    service.undo()
    assert len(service.course.students) == 1
    assert 's002' not in service.course.students
