'''Иерархия исключений приложения.'''


class CourseTrackerError(Exception):
    'Базовое исключение приложения.'''
    pass


class ValidationError(CourseTrackerError):
    '''Нарушение инвариантов модели.'''
    pass


class NotFoundError(CourseTrackerError):
    '''Объект не найден.'''
    pass


class DuplicateError(CourseTrackerError):
    '''Попытка создать дубликат.'''
    pass


class StorageError(CourseTrackerError):
    '''Ошибка чтения/записи файлов.'''
    pass


class TransactionError(CourseTrackerError):
    '''Ошибка транзакции.'''
    pass
