'''Тесты моделей.'''
import pytest
from datetime import date
from course_tracker.models import Student, Laboratory, Submission
from course_tracker.exceptions import ValidationError


def test_student_is_created():
    '''Создание корректного студента.'''
    student = Student('s001', 'Анна Смирнова', 'P3120')
    assert student.student_id == 's001'
    assert student.full_name == 'Анна Смирнова'
    assert student.is_active is True


def test_student_rejects_empty_id():
    '''Отклонение пустого ID.'''
    with pytest.raises(ValidationError):
        Student('', 'Анна', 'P3120')


def test_student_rejects_id_with_space():
    '''Отклонение ID с пробелом.'''
    with pytest.raises(ValidationError):
        Student('s 001', 'Анна', 'P3120')


def test_student_rejects_empty_name():
    '''Отклонение пустого имени.'''
    with pytest.raises(ValidationError):
        Student('s001', '', 'P3120')


def test_laboratory_is_created():
    '''Создание корректной работы.'''
    lab = Laboratory('lab_01', 'Базовые типы', 'Описание', 100.0, date(2026, 10, 15), {'python'})
    assert lab.lab_id == 'lab_01'
    assert lab.max_score == 100.0
    assert 'python' in lab.tags


def test_laboratory_rejects_empty_title():
    '''Отклонение пустого названия.'''
    with pytest.raises(ValidationError):
        Laboratory('lab_01', '', 'Описание', 100.0, date(2026, 10, 15))


def test_laboratory_rejects_negative_max():
    '''Отклонение отрицательного максимума.'''
    with pytest.raises(ValidationError):
        Laboratory('lab_01', 'Тест', 'Описание', -10.0, date(2026, 10, 15))


def test_submission_rejects_too_large_score():
    '''Отклонение слишком большого балла.'''
    with pytest.raises(ValidationError):
        Submission('s001', 'lab_01', 1, 101.0, 100.0)


def test_submission_rejects_negative_score():
    '''Отклонение отрицательного балла.'''
    with pytest.raises(ValidationError):
        Submission('s001', 'lab_01', 1, -5.0, 100.0)


def test_submission_rejects_zero_attempt():
    '''Отклонение нулевой попытки.'''
    with pytest.raises(ValidationError):
        Submission('s001', 'lab_01', 0, 50.0, 100.0)
