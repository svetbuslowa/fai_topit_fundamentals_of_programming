'''Точка входа.'''
import logging
from .cli import CLI


def main():
    '''Запуск приложения.'''
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    cli = CLI()
    cli.run()


if __name__ == '__main__':
    main()
