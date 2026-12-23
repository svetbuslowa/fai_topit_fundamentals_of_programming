'''Консольный интерфейс.'''
import shlex
import logging
from datetime import datetime

from .services import CourseService
from .exceptions import CourseTrackerError

logger = logging.getLogger(__name__)


class CLI:
    '''Интерактивный консольный интерфейс.'''
    
    def __init__(self):
        self.service = CourseService()
        self.handlers = {
            'help': self.cmd_help,
            'exit': self.cmd_exit,
            'student': self.cmd_student,
            'lab': self.cmd_lab,
            'submit': self.cmd_submit,
            'submission': self.cmd_submission,
            'history': self.cmd_history,
            'report': self.cmd_report,
            'top': self.cmd_top,
            'import': self.cmd_import,
            'export': self.cmd_export,
            'save': self.cmd_save,
            'snapshot': self.cmd_snapshot,
            'undo': self.cmd_undo,
            'memory': self.cmd_memory,
        }
    
    def run(self):
        '''Основной цикл.'''
        print('CourseTracker 1.0')
        print('Введите help для просмотра команд.')
        
        while True:
            try:
                line = input('course-tracker> ').strip()
                if not line:
                    continue
                
                try:
                    parts = shlex.split(line)
                except ValueError as e:
                    print(f'Ошибка парсинга команды: {e}')
                    continue
                
                if not parts:
                    continue
                
                command = parts[0]
                args = parts[1:]
                
                handler = self.handlers.get(command)
                if handler:
                    handler(args)
                else:
                    print(f'Неизвестная команда: {command}')
                    
            except EOFError:
                print()
                break
            except KeyboardInterrupt:
                print('\nИспользуйте "exit" для выхода.')
                continue
    
    def cmd_help(self, args):
        '''Справка.'''
        print('''
Доступные команды:
  help                              - эта справка
  exit                              - выйти из приложения
  
  student add <id> '<ФИО>' <группа> - добавить студента
  student list [--sort name|group|id] - список студентов
  student show <id>                 - показать студента
  student deactivate <id>           - деактивировать
  student activate <id>             - активировать
  student search <подстрока>        - поиск
  
  lab add <id> '<название>' <max> <дата> [теги] - добавить работу
  lab list                          - список работ
  lab show <id>                     - показать работу
  lab search <подстрока>            - поиск
  
  submit <sid> <lid> <score> '<комментарий>' - создать попытку
  submission accept <sid> <lid> <attempt>    - принять попытку
  submission reject <sid> <lid> <attempt> '<причина>' - отклонить
  history <sid>                     - история попыток
  
  report student <sid>              - отчёт по студенту
  report group                      - отчёт по группе
  report lab <lid>                  - отчёт по работе
  report missing                    - несданные работы
  top <N>                           - рейтинг топ-N
  
  import students <file.csv>        - импорт студентов
  import submissions <file.csv>     - импорт попыток
  export json <file.json>           - экспорт в JSON
  export csv <file.csv>             - экспорт в CSV
  save                              - сохранить состояние
  
  snapshot create                   - создать снимок
  snapshot restore                  - восстановить снимок
  undo                              - отменить последнее изменение
  
  memory                            - информация о памяти
  memory profile                    - сравнение памяти
''')
    
    def cmd_exit(self, args):
        '''Выход.'''
        try:
            self.service.save()
            print('Данные сохранены.')
        except Exception as e:
            print(f'Ошибка сохранения: {e}')
        print('Работа завершена.')
        exit(0)
    
    def cmd_student(self, args):
        '''Команды работы со студентами.'''
        if not args:
            print('Используйте: student add|list|show|deactivate|activate|search')
            return
        
        subcmd = args[0]
        
        if subcmd == 'add' and len(args) >= 4:
            try:
                self.service.add_student(args[1], args[2], args[3])
                print(f'Студент {args[1]} добавлен.')
            except CourseTrackerError as e:
                print(f'Ошибка: {e}')
        
        elif subcmd == 'list':
            sort_by = 'name'
            if '--sort' in args and len(args) > args.index('--sort') + 1:
                sort_by = args[args.index('--sort') + 1]
            
            students = self.service.course.list_students(sort_by)
            for s in students:
                status = 'активен' if s.is_active else 'деактивирован'
                print(f'{s.student_id}  {s.full_name}  {s.group}  [{status}]')
        
        elif subcmd == 'show' and len(args) >= 2:
            try:
                student = self.service.course.get_student(args[1])
                print(f'ID: {student.student_id}')
                print(f'ФИО: {student.full_name}')
                print(f'Группа: {student.group}')
                print(f'Дата регистрации: {student.registered_at}')
                print(f'Статус: {'активен' if student.is_active else 'деактивирован'}')
            except CourseTrackerError as e:
                print(f'Ошибка: {e}')
        
        elif subcmd == 'deactivate' and len(args) >= 2:
            try:
                self.service.deactivate_student(args[1])
                print(f'Студент {args[1]} деактивирован.')
            except CourseTrackerError as e:
                print(f'Ошибка: {e}')
        
        elif subcmd == 'activate' and len(args) >= 2:
            try:
                self.service.activate_student(args[1])
                print(f'Студент {args[1]} активирован.')
            except CourseTrackerError as e:
                print(f'Ошибка: {e}')
        
        elif subcmd == 'search' and len(args) >= 2:
            query = ' '.join(args[1:])
            students = self.service.course.search_students(query)
            if students:
                for s in students:
                    print(f'{s.student_id}  {s.full_name}  {s.group}')
            else:
                print('Ничего не найдено.')
        
        else:
            print('Неверный синтаксис. Используйте: help')
    
    def cmd_lab(self, args):
        '''Команды работы с работами.'''
        if not args:
            print('Используйте: lab add|list|show|search')
            return
        
        subcmd = args[0]
        
        if subcmd == 'add' and len(args) >= 5:
            try:
                tags = args[4].split(',') if len(args) > 4 else []
                self.service.add_lab(args[1], args[2], '', float(args[3]), args[4] if len(args) > 4 else '2026-12-31', tags)
                print(f'Лабораторная работа {args[1]} добавлена.')
            except (CourseTrackerError, ValueError) as e:
                print(f'Ошибка: {e}')
        
        elif subcmd == 'list':
            for lab in self.service.course.labs.values():
                print(f'{lab.lab_id}  {lab.title}  max={lab.max_score}  deadline={lab.deadline}')
        
        elif subcmd == 'show' and len(args) >= 2:
            try:
                lab = self.service.course.get_lab(args[1])
                print(f'ID: {lab.lab_id}')
                print(f'Название: {lab.title}')
                print(f'Описание: {lab.description}')
                print(f'Макс. балл: {lab.max_score}')
                print(f'Дедлайн: {lab.deadline}')
                print(f'Теги: {', '.join(lab.tags) if lab.tags else 'нет'}')
            except CourseTrackerError as e:
                print(f'Ошибка: {e}')
        
        elif subcmd == 'search' and len(args) >= 2:
            query = ' '.join(args[1:])
            labs = self.service.course.search_labs(query)
            if labs:
                for lab in labs:
                    print(f'{lab.lab_id}  {lab.title}')
            else:
                print('Ничего не найдено.')
        
        else:
            print('Неверный синтаксис. Используйте: help')
    
    def cmd_submit(self, args):
        '''Создать попытку.'''
        if len(args) < 3:
            print('Используйте: submit <sid> <lid> <score> [комментарий]')
            return
        
        try:
            comment = args[3] if len(args) > 3 else ''
            attempt = self.service.submit(args[0], args[1], float(args[2]), comment)
            print(f'Сохранена попытка № {attempt}.')
        except CourseTrackerError as e:
            print(f'Ошибка: {e}')
    
    def cmd_submission(self, args):
        '''Управление попытками.'''
        if not args:
            print('Используйте: submission accept|reject')
            return
        
        subcmd = args[0]
        
        if subcmd == 'accept' and len(args) >= 4:
            try:
                self.service.accept_submission(args[1], args[2], int(args[3]))
                print('Попытка принята.')
            except CourseTrackerError as e:
                print(f'Ошибка: {e}')
        
        elif subcmd == 'reject' and len(args) >= 5:
            try:
                self.service.reject_submission(args[1], args[2], int(args[3]), args[4])
                print('Попытка отклонена.')
            except CourseTrackerError as e:
                print(f'Ошибка: {e}')
        
        else:
            print('Неверный синтаксис.')
    
    def cmd_history(self, args):
        '''История попыток.'''
        if not args:
            print('Используйте: history <sid>')
            return
        
        student_id = args[0]
        subs = [s for s in self.service.course.submissions if s.student_id == student_id]
        
        if subs:
            for s in subs:
                print(f'Попытка {s.attempt}: {s.score}/{s.max_score} [{s.status}] - {s.comment}')
        else:
            print('История пуста.')
    
    def cmd_report(self, args):
        '''Отчёты.'''
        if not args:
            print('Используйте: report student|group|lab|missing')
            return
        
        subcmd = args[0]
        
        if subcmd == 'student' and len(args) >= 2:
            student_id = args[1]
            try:
                student = self.service.course.get_student(student_id)
                missing = self.service.course.missing_labs(student_id)
                total_labs = len(self.service.course.labs)
                done = total_labs - len(missing)
                best = max([s.score for s in self.service.course.submissions if s.student_id == student_id], default=0)
                
                print(f'{student.full_name}')
                print(f'Выполнено работ: {done}/{total_labs}')
                print(f'Лучший результат: {best:.2f}')
            except CourseTrackerError as e:
                print(f'Ошибка: {e}')
        
        elif subcmd == 'group':
            print(self.service.report_group())
        
        elif subcmd == 'lab' and len(args) >= 2:
            lab_id = args[1]
            try:
                lab = self.service.course.get_lab(lab_id)
                subs = [s for s in self.service.course.submissions if s.laboratory_id == lab_id]
                
                print(f'Отчёт по работе: {lab.title}')
                print(f'Всего попыток: {len(subs)}')
                
                if subs:
                    avg = sum(s.score for s in subs) / len(subs)
                    print(f'Средний балл: {avg:.2f}')
            except CourseTrackerError as e:
                print(f'Ошибка: {e}')
        
        elif subcmd == 'missing':
            for student in self.service.course:
                missing = self.service.course.missing_labs(student.student_id)
                if missing:
                    print(f'{student.full_name}: {', '.join(l.lab_id for l in missing)}')
        
        else:
            print('Неверный синтаксис.')
    
    def cmd_top(self, args):
        '''Рейтинг.'''
        if not args:
            print('Используйте: top <N>')
            return
        
        try:
            n = int(args[0])
            ranked = self.service.course.ranking()[:n]
            
            for i, (student, avg) in enumerate(ranked, 1):
                print(f'{i}. {student.full_name} — {avg:.2f}')
        except ValueError:
            print('N должно быть числом.')
    
    def cmd_import(self, args):
        '''Импорт.'''
        if len(args) < 2:
            print('Используйте: import students|submissions <file.csv>')
            return
        
        subcmd = args[0]
        path = args[1]
        
        try:
            if subcmd == 'students':
                accepted, rejected = self.service.import_students(path)
            elif subcmd == 'submissions':
                accepted, rejected = self.service.import_submissions(path)
            else:
                print('Неверный тип импорта.')
                return
            
            print(f'Принято: {accepted}, отклонено: {len(rejected)}')
            if rejected:
                print('Причины отклонения:')
                for r in rejected[:5]:
                    print(f'  {r}')
        except CourseTrackerError as e:
            print(f'Ошибка: {e}')
    
    def cmd_export(self, args):
        '''Экспорт.'''
        if len(args) < 2:
            print('Используйте: export json|csv <file>')
            return
        
        subcmd = args[0]
        path = args[1]
        
        try:
            if subcmd == 'json':
                self.service.export_json(path)
            elif subcmd == 'csv':
                self.service.export_csv(path)
            else:
                print('Неверный формат.')
                return
            
            print(f'Данные экспортированы в {path}.')
        except CourseTrackerError as e:
            print(f'Ошибка: {e}')
    
    def cmd_save(self, args):
        '''Сохранить.'''
        try:
            self.service.save()
            print('Данные сохранены.')
        except CourseTrackerError as e:
            print(f'Ошибка: {e}')
    
    def cmd_snapshot(self, args):
        '''Снимки.'''
        if not args:
            print('Используйте: snapshot create|restore')
            return
        
        subcmd = args[0]
        
        try:
            if subcmd == 'create':
                self.service.create_snapshot()
                print('Снимок создан.')
            elif subcmd == 'restore':
                self.service.restore_snapshot()
                print('Снимок восстановлен.')
            else:
                print('Неверная команда.')
        except CourseTrackerError as e:
            print(f'Ошибка: {e}')
    
    def cmd_undo(self, args):
        '''Отмена.'''
        try:
            self.service.undo()
            print('Последнее изменение отменено.')
        except CourseTrackerError as e:
            print(f'Ошибка: {e}')
    
    def cmd_memory(self, args):
        '''Память.'''
        if not args:
            print(self.service.memory_info())
        elif args[0] == 'profile':
            print(self.service.memory_profile())
        else:
            print('Используйте: memory [profile]')
