'''Декораторы.'''
import functools
import logging

logger = logging.getLogger(__name__)


def logged(func):
    '''Декоратор для логирования вызовов.'''
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug(f'Вызов {func.__name__} с args={args}, kwargs={kwargs}')
        try:
            result = func(*args, **kwargs)
            logger.debug(f'{func.__name__} завершился успешно')
            return result
        except Exception as e:
            logger.error(f'{func.__name__} вызвал исключение: {e}')
            raise
    return wrapper
