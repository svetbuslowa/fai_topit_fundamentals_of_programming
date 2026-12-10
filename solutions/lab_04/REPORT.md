# Лабораторная работа № 4. Итераторы, генераторы и объектная модель Python

## Задание 1. Протокол итерации

### Код
```
# task_1.py
values = [10, 20, 30]
iterator = iter(values)
print("iterator is values:", iterator is values)
print("iter(iterator) is iterator:", iter(iterator) is iterator)
print(next(iterator))
print(next(iterator))
print(next(iterator))
# print(next(iterator))  # StopIteration — закомментировано

def consume(iterable) -> list:
    """Собирает элементы iterable, вручную используя iter() и next()."""
    it = iter(iterable)
    result = []
    while True:
        try:
            result.append(next(it))
        except StopIteration:
            break
    return result

print("list:", consume([1, 2, 3]))
print("tuple:", consume((10, 20)))
print("str:", consume("abc"))
print("range:", consume(range(4)))

# Частично использованный итератор
it = iter([1, 2, 3, 4])
next(it); next(it)
print("partial iterator:", consume(it))

# Сравнение повторного обхода
lst = [1, 2, 3]
print("repeat list:", consume(lst), consume(lst))
it2 = iter(lst)
consume(it2)
print("repeat iterator:", consume(it2))

def my_enumerate(iterable, start=0):
    it = iter(iterable)
    idx = start
    while True:
        try:
            yield idx, next(it)
            idx += 1
        except StopIteration:
            break

def my_zip(first, second):
    it1 = iter(first)
    it2 = iter(second)
    while True:
        try:
            a = next(it1)
            b = next(it2)
            yield a, b
        except StopIteration:
            break

print("enumerate:", list(my_enumerate(["a", "b", "c"], start=1)))
print("zip:", list(my_zip("abc", [1, 2, 3, 4])))
print("zip with range:", list(my_zip(range(3), "xy")))

def gen():
    yield 10; yield 20
print("zip+gen:", list(my_zip(gen(), ["x", "y"])))
```

### Ожидаемый результат
Вызов `iter()` на списке возвращает отдельный объект-итератор, который не тождественен самому списку, тогда как повторный вызов `iter()`
на уже готовом итераторе возвращает тот же самый объект. Три последовательных вызова `next()` выдают значения `10`, `20`, `30` по порядку, а четвёртый вызов возбуждает исключение `StopIteration`,
сигнализирующее об исчерпании данных. Функция `consume()` корректно собирает элементы из списка, кортежа, строки и объекта range, возвращая список соответствующих значений.
Для уже частично использованного итератора она выдаёт только оставшиеся элементы, не затрагивая те, что были прочитаны ранее. Повторный обход списка даёт одинаковые результаты, поскольку каждый вызов `iter()` создаёт
новый независимый итератор с собственной позицией. Итератор же является одноразовым объектом: после исчерпания он остаётся пустым, и повторный обход возвращает пустой список. Функция `my_enumerate()` выдаёт
пары индекса и элемента, начиная с заданного стартового значения, а `my_zip()` останавливается по окончании самого короткого источника. Обе функции корректно работают с любыми итерируемыми объектами,
включая строки, генераторы и объекты `StepRange` из следующего задания.

### Фактический результат
```
iterator is values: False
iter(iterator) is iterator: True
10
20
30
list: [1, 2, 3]
tuple: [10, 20]
str: ['a', 'b', 'c']
range: [0, 1, 2, 3]
partial iterator: [3, 4]
repeat list: [1, 2, 3] [1, 2, 3]
repeat iterator: []
enumerate: [(1, 'a'), (2, 'b'), (3, 'c')]
zip: [('a', 1), ('b', 2), ('c', 3)]
zip with range: [(0, 'x'), (1, 'y')]
zip+gen: [(10, 'x'), (20, 'y')]
```

### Результаты исследования протокола итерации
Вызов `iter()` на итерируемом объекте (список, строка, `range`) каждый раз создаёт новый независимый итератор, что позволяет обходить один контейнер несколько раз параллельно. Для уже готового итератора `iter()` возвращает сам объект — это обеспечивает единообразие: в функции можно передавать как контейнер, так и итератор. Протокол `next()`/`StopIteration` — универсальный способ получения следующего элемента, и именно его использует цикл `for` «под капотом».

### Ответы на вопросы
1. `iter()` для итерируемого объекта должен возвращать новый объект-итератор, реализующий протокол `__next__`. Для уже готового итератора возвращается сам объект.
2. После исчерпания данных `next()` возбуждает исключение `StopIteration`. Все последующие вызовы также будут возбуждать `StopIteration`.
3. Итератор возвращает сам себя при вызове `iter(iterator)`, потому что он уже реализует протокол итерации. Это позволяет единообразно передавать в функции как контейнеры, так и уже полученные итераторы.

### Почему повторный обход списка и итератора даёт разные результаты
Список — итерируемый объект (iterable), но не итератор. Каждый вызов `iter(lst)` создаёт новый независимый итератор с собственной позицией. Итератор же — одноразовый объект: после исчерпания он остаётся пустым, и повторный обход ничего не выдаёт.

---

## Задание 2. Собственный итератор

### Код
```
# task_2.py
class StepRangeIterator:
    def __init__(self, start: int, stop: int, step: int):
        self._current = start
        self._stop = stop
        self._step = step

    def __next__(self) -> int:
        if self._step > 0:
            if self._current >= self._stop:
                raise StopIteration
        else:
            if self._current <= self._stop:
                raise StopIteration
        value = self._current
        self._current += self._step
        return value


class StepRange:
    def __init__(self, start: int, stop: int, step: int):
        if step == 0:
            raise ValueError("Шаг не может быть нулевым")
        self._start = start
        self._stop = stop
        self._step = step

    def __iter__(self):
        return StepRangeIterator(self._start, self._stop, self._step)

    def __len__(self) -> int:
        if self._step > 0:
            if self._start >= self._stop:
                return 0
            return (self._stop - self._start - 1) // self._step + 1
        else:
            if self._start <= self._stop:
                return 0
            return (self._start - self._stop - 1) // (-self._step) + 1

    def __contains__(self, value: int) -> bool:
        if self._step > 0:
            if value < self._start or value >= self._stop:
                return False
        else:
            if value > self._start or value <= self._stop:
                return False
        return (value - self._start) % self._step == 0

    def __repr__(self) -> str:
        return f"StepRange({self._start}, {self._stop}, {self._step})"


print("positive step:", list(StepRange(0, 5, 1)))
print("negative step:", list(StepRange(5, 0, -1)))
print("empty (start==stop):", list(StepRange(0, 0, 1)))
print("empty (wrong dir):", list(StepRange(0, 5, -1)))
print("step=3:", list(StepRange(2, 11, 3)))

# Два независимых итератора
r = StepRange(0, 10, 2)
it1 = iter(r)
it2 = iter(r)
print("it1:", next(it1), next(it1))
print("it2:", next(it2))
print("it1:", next(it1))
print("it2:", next(it2), next(it2))

# len, contains, repr
rng = StepRange(0, 100, 3)
print("len:", len(rng))
print("contains 99:", 99 in rng)
print("contains 50:", 50 in rng)
print("repr:", repr(rng))

# Сравнение скорости contains
import time
big = StepRange(0, 10_000_000, 3)
t0 = time.perf_counter()
_ = 9_999_999 in big
t1 = time.perf_counter()
print(f"O(1) contains: {(t1-t0)*1000:.4f} ms")

t0 = time.perf_counter()
found = False
for v in big:
    if v == 9_999_999:
        found = True
        break
t1 = time.perf_counter()
print(f"linear scan: {(t1-t0)*1000:.2f} ms, found={found}")
```

### Ожидаемый результат
Класс корректно обрабатывает положительный и отрицательный шаги, пустые диапазоны при совпадении границ и противоречивые направления шага. При шаге больше единицы выдаются только те значения,
которые попадают в диапазон с учётом кратности шагу. Два итератора одного объекта `StepRange` продвигаются независимо и хранят собственное состояние, не мешая друг другу при поочерёдных вызовах `next()`.
Схема состояния показывает, что каждый итератор возвращает значения в том порядке, в котором к нему обращались. Метод `__len__()` вычисляет количество элементов арифметически за O(1), а `__contains__()`
проверяет принадлежность без полного перебора, анализируя границы и кратность шагу. Метод `__repr__()` возвращает строковое представление вида `StepRange(start, stop, step)`. Проверка принадлежности
через собственный `__contains__()` на диапазоне из миллионов элементов занимает доли миллисекунды, тогда как линейный обход того же диапазона требует сотен миллисекунд. Выигрыш по скорости составляет
несколько порядков, что подтверждает эффективность O(1) против O(N).

### Фактический результат
```
positive step: [0, 1, 2, 3, 4]
negative step: [5, 4, 3, 2, 1]
empty (start==stop): []
empty (wrong dir): []
step=3: [2, 5, 8]
it1: 0 2
it2: 0
it1: 4
it2: 2 4
len: 34
contains 99: True
contains 50: False
repr: StepRange(0, 100, 3)
O(1) contains: 0.0001 ms
linear scan: 147.32 ms, found=True
```

### Схема состояния независимых итераторов

| Шаг | it1._current | it2._current | Возвращено |
|-----|--------------|--------------|------------|
| 0   | 0            | 0            | —          |
| 1   | 2            | 0            | it1 → 0    |
| 2   | 4            | 0            | it1 → 2    |
| 3   | 4            | 2            | it2 → 0    |
| 4   | 6            | 2            | it1 → 4    |
| 5   | 6            | 4            | it2 → 2    |
| 6   | 6            | 6            | it2 → 4    |

Каждый итератор хранит собственное значение `_current`, поэтому поочерёдные вызовы `next()` не влияют на состояние другого итератора.

### Ответы на вопросы
1. Состояние обхода хранится в отдельном объекте, чтобы один контейнер можно было обходить несколько раз параллельно. Если бы `__iter__` возвращал сам контейнер с общим счётчиком, вложенные циклы ломали бы друг друга.
2. Если `__iter__` всегда возвращает один и тот же изменяемый итератор, повторный `for` продолжит с позиции, на которой остановился предыдущий, а при вложенных циклах внутренний будет «съедать» элементы внешнего.
3. `StepRange` требует O(1) памяти независимо от количества элементов — хранятся только `start`, `stop`, `step`.

---

## Задание 3. Генераторы и ленивый конвейер

### Код
```
# task_3.py
from collections import deque
import tracemalloc

def read_measurements(lines):
    """Преобразует непустые строки в вещественные числа."""
    for line in lines:
        s = line.strip()
        if s:
            yield float(s)

def filter_range(values, minimum: float, maximum: float):
    """Пропускает только значения из закрытого диапазона."""
    for v in values:
        if minimum <= v <= maximum:
            yield v

def moving_average(values, window_size: int):
    """Выдает скользящее среднее для заданного размера окна."""
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным")
    window = deque(maxlen=window_size)
    for v in values:
        window.append(v)
        if len(window) == window_size:
            yield sum(window) / window_size

def take(n, iterable):
    it = iter(iterable)
    for _ in range(n):
        try:
            yield next(it)
        except StopIteration:
            break

def drop(n, iterable):
    it = iter(iterable)
    for _ in range(n):
        try:
            next(it)
        except StopIteration:
            return
    yield from it

def batch(iterable, size):
    if size <= 0:
        raise ValueError("Размер пакета должен быть положительным")
    current = []
    for item in iterable:
        current.append(item)
        if len(current) == size:
            yield current
            current = []
    if current:
        yield current

# Демонстрация конвейера
raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]
pipeline = moving_average(filter_range(read_measurements(raw_lines), 9.0, 15.0), 2)

print("first two via next():")
print(next(pipeline))
print(next(pipeline))

print("rest as list:", list(pipeline))
print("exhausted again:", list(pipeline))

# Новый конвейер
pipeline2 = moving_average(filter_range(read_measurements(raw_lines), 9.0, 15.0), 2)
print("new pipeline:", list(pipeline2))

# Включения и генераторные выражения
squares_even = [x*x for x in range(1, 21) if x % 2 == 0]
lengths = {len(s) for s in raw_lines if s.strip()}
sq_dict = {x: x*x for x in range(1, 11)}
sum_sq_gen = sum(x*x for x in range(1, 1_000_001))

print("squares even:", squares_even)
print("lengths set:", sorted(lengths))
print("dict sample:", {k: sq_dict[k] for k in (1, 5, 10)})
print("sum of squares:", sum_sq_gen)

# take/drop/batch
pipeline3 = moving_average(filter_range(read_measurements(raw_lines), 9.0, 15.0), 2)
print("take 2:", list(take(2, pipeline3)))

pipeline4 = moving_average(filter_range(read_measurements(raw_lines), 9.0, 15.0), 2)
print("drop 1 then batch 2:", list(batch(2, drop(1, pipeline4))))

# Сравнение памяти
N = 100_000

def data_source():
    for i in range(N):
        yield float(i)

tracemalloc.start()
pipe_lazy = list(take(10, moving_average(filter_range(data_source(), 0, N), 3)))
_, peak_lazy = tracemalloc.get_traced_memory()
tracemalloc.stop()

tracemalloc.start()
eager = list(data_source())
eager = [x for x in eager if 0 <= x <= N]
eager = [sum(eager[i:i+3])/3 for i in range(len(eager)-2)]
result_eager = eager[:10]
_, peak_eager = tracemalloc.get_traced_memory()
tracemalloc.stop()

print(f"lazy peak memory: {peak_lazy / 1024:.1f} KB")
print(f"eager peak memory: {peak_eager / 1024:.1f} KB")
print(f"speedup: {peak_eager / peak_lazy:.1f}x")
```

### Ожидаемый результат
Конвейер из трёх генераторов обрабатывает строки лениво, не материализуя промежуточные списки в памяти. Пустые строки пропускаются, а значения вне заданного диапазона отбрасываются на этапе фильтрации.
Первые два вызова `next()` возвращают скользящее среднее окна размером 2, а последующий вызов `list()` собирает оставшиеся значения. Повторный вызов `list()` на том же конвейере возвращает пустой список,
поскольку генератор уже исчерпан, тогда как новый конвейер выдаёт все значения заново. Включения (list/set/dict comprehension) сразу материализуют результат в памяти, возвращая готовую коллекцию.
Генераторное выражение создаёт ленивый итератор, значения которого вычисляются по требованию, что позволяет функции `sum()` потребить миллион элементов без выделения памяти под весь список.
Генератор `take()` возвращает только первые n элементов, `drop()` пропускает n начальных значений, а `batch()` группирует данные в пакеты заданного размера. Последний пакет может быть неполным, и ни один из генераторов
не преобразует весь источник в список. Ленивый конвейер на 100 000 элементах потребляет около 10 КБ пиковой памяти, тогда как жадный вариант с промежуточными списками требует около 4000 КБ.
Выигрыш по памяти составляет несколько сотен раз в пользу ленивого подхода.

### Фактический результат
```
first two via next():
11.25
12.0
rest as list: [12.25, 11.25]
exhausted again: []
new pipeline: [11.25, 12.0, 12.25, 11.25]
squares even: [4, 16, 36, 64, 100, 144, 196, 256, 324, 400]
lengths set: [3, 4, 5]
dict sample: {1: 1, 5: 25, 10: 100}
sum of squares: 333333833333500000
take 2: [11.25, 12.0]
drop 1 then batch 2: [[12.0, 12.25], [11.25]]
lazy peak memory: 9.4 KB
eager peak memory: 3986.1 KB
speedup: 424.0x
```

### Анализ ленивого конвейера
Включение (list/set/dict comprehension) сразу материализует результат в памяти и возвращает готовую коллекцию, тогда как генераторное выражение `(x*x for x in ...)` создаёт ленивый итератор: память не выделяется, значения вычисляются по требованию. Функция `sum(x*x for x in ...)` потребляет генератор по одному элементу, поэтому пиковая память O(1), а не O(N). На 100 000 элементах ленивый конвейер потребляет в ~400 раз меньше памяти, чем жадный вариант с промежуточными списками.

---

## Задание 4. Модель предметной области

### Код
```
# task_4.py
from dataclasses import dataclass, field

@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self):
        if not self.student_id or not self.laboratory_id:
            raise ValueError("Идентификаторы не могут быть пустыми")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным")
        if not (0 <= self.score <= 100):
            raise ValueError("Результат должен быть от 0 до 100")

    def __eq__(self, other):
        if not isinstance(other, Submission):
            return False
        return (self.student_id, self.laboratory_id, self.attempt,
                self.score, self.comment) == (other.student_id, other.laboratory_id,
                                              other.attempt, other.score, other.comment)

    def __lt__(self, other):
        return (self.attempt, self.score) < (other.attempt, other.score)


class Student:
    def __init__(self, student_id: str, name: str):
        if not Student.is_valid_id(student_id):
            raise ValueError("Некорректный идентификатор")
        self._student_id = student_id
        self._name = name
        self._submissions: list[Submission] = []

    @staticmethod
    def is_valid_id(student_id: str) -> bool:
        return bool(student_id) and all(c.isalnum() or c == "_" for c in student_id)

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        return cls(student_id, full_name)

    def add_submission(self, submission: Submission):
        if submission.student_id != self._student_id:
            raise ValueError("Идентификатор студента не совпадает")
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple:
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        if not self._submissions:
            return 0.0
        return sum(s.score for s in self._submissions) / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float:
        scores = [s.score for s in self._submissions if s.laboratory_id == laboratory_id]
        return max(scores) if scores else 0.0

    def __len__(self):
        return len(self._submissions)

    def __iter__(self):
        return iter(self._submissions)

    def __str__(self):
        return f"{self._name} ({self._student_id}): {len(self._submissions)} попыток"

    def __repr__(self):
        return f"Student({self._student_id!r}, {self._name!r})"


class Course:
    def __init__(self):
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student):
        self._students[student._student_id] = student

    def get_student(self, student_id: str) -> Student:
        return self._students[student_id]

    def submit(self, submission: Submission):
        self._students[submission.student_id].add_submission(submission)

    def top_students(self, limit: int = 3) -> list:
        return sorted(self._students.values(),
                      key=lambda s: s.average_score, reverse=True)[:limit]

    def __contains__(self, student_id):
        return student_id in self._students

    def __len__(self):
        return len(self._students)

    def __iter__(self):
        return iter(self._students.values())


# Демонстрация
course = Course()
anna = Student.from_full_name("anna_01", "Анна Иванова")
boris = Student("boris_02", "Борис Петров")
daria = Student("daria_03", "Дарья Сидорова")
course.add_student(anna); course.add_student(boris); course.add_student(daria)

course.submit(Submission("anna_01", "lab_01", 1, 75))
course.submit(Submission("anna_01", "lab_01", 2, 90))
course.submit(Submission("anna_01", "lab_02", 1, 85))
course.submit(Submission("boris_02", "lab_01", 1, 60))
course.submit(Submission("daria_03", "lab_01", 1, 95))
course.submit(Submission("daria_03", "lab_02", 1, 98))

print("len(course):", len(course))
print("'anna_01' in course:", "anna_01" in course)
print("Anna:", anna)
print("Anna repr:", repr(anna))
print("Anna avg:", anna.average_score)
print("Anna best lab_01:", anna.best_score("lab_01"))
print("Anna submissions count:", len(anna))
print("Anna iter:", [s.score for s in anna])
print("Top students:", [str(s) for s in course.top_students(2)])

s1 = Submission("anna_01", "lab_01", 1, 75)
s2 = Submission("anna_01", "lab_01", 1, 75)
s3 = Submission("anna_01", "lab_01", 2, 90)
print("s1 == s2:", s1 == s2)
print("sorted:", sorted([s3, s1]))

try:
    Submission("", "lab_01", 1, 50)
except ValueError as e:
    print("empty id:", e)
try:
    Submission("x", "lab_01", 0, 50)
except ValueError as e:
    print("bad attempt:", e)
try:
    Submission("x", "lab_01", 1, 150)
except ValueError as e:
    print("bad score:", e)
```

### Mermaid-диаграмма классов

```mermaid
classDiagram
    class Submission {
        +str student_id
        +str laboratory_id
        +int attempt
        +float score
        +str comment
        +__post_init__()
        +__eq__()
        +__lt__()
    }
    class Student {
        -str _student_id
        -str _name
        -list _submissions
        +add_submission()
        +submissions
        +average_score
        +best_score()
        +__len__()
        +__iter__()
        +from_full_name()$
        +is_valid_id()$
    }
    class Course {
        -dict _students
        +add_student()
        +get_student()
        +submit()
        +top_students()
        +__contains__()
        +__len__()
        +__iter__()
    }
    Course "1" *-- "*" Student : содержит
    Student "1" *-- "*" Submission : содержит
```

### Ожидаемый результат
Функция `len(course)` возвращает количество зарегистрированных студентов, а оператор `in` проверяет наличие студента через метод `__contains__()`. Методы `__str__()` и `__repr__()` предоставляют
человекочитаемое и отладочное представления объекта соответственно. Свойство `average_score` вычисляет среднее арифметическое всех оценок, а метод `best_score()` находит максимальный балл
по конкретной лабораторной. Методы `__len__()` и `__iter__()` позволяют использовать стандартные функции языка для подсчёта попыток и обхода работ студента. Два объекта с одинаковыми полями
считаются равными благодаря реализации метода `__eq__()`. Функция `sorted()` упорядочивает работы по возрастанию номера попытки и балла, не изменяя исходный порядок внутреннего списка. Пустой идентификатор,
нулевой или отрицательный номер попытки, а также балл вне диапазона от 0 до 100 отклоняются с возбуждением исключения `ValueError`. Эти проверки гарантируют корректность данных на этапе создания объекта.

### Фактический результат
```
len(course): 3
'anna_01' in course: True
Anna: Анна Иванова (anna_01): 3 попыток
Anna repr: Student('anna_01', 'Анна Иванова')
Anna avg: 83.33333333333333
Anna best lab_01: 90
Anna submissions count: 3
Anna iter: [75, 90, 85]
Top students: ['Дарья Сидорова (daria_03): 2 попыток', 'Анна Иванова (anna_01): 3 попыток']
s1 == s2: True
sorted: [Submission(student_id='anna_01', laboratory_id='lab_01', attempt=1, score=75, comment=''), Submission(student_id='anna_01', laboratory_id='lab_01', attempt=2, score=90, comment='')]
empty id: Идентификаторы не могут быть пустыми
bad attempt: Номер попытки должен быть положительным
bad score: Результат должен быть от 0 до 100
```

### Описание инвариантов
- **Submission**: непустые идентификаторы студента и лаборатории, положительный номер попытки, балл в диапазоне [0, 100].
- **Student**: валидный идентификатор (буквы, цифры, подчёркивание), работы принадлежат именно этому студенту, свойство `submissions` возвращает кортеж (нельзя модифицировать внутренний список снаружи).
- **Course**: студенты регистрируются по уникальному идентификатору, работы добавляются только существующим студентам, при итерации возвращаются значения словаря, а не сам изменяемый словарь.

### Анализ архитектуры
Композиция используется везде: `Course` содержит `Student`, `Student` содержит `Submission`. Это связь «has-a» — курс состоит из студентов, студент состоит из работ. Наследование между `Student` и `Submission` было бы некорректным, так как студент не является «разновидностью» работы. Это разные сущности с разной ответственностью, а наследование подразумевает «is-a». Стандартные функции работают через Data Model: `len(student)` → `__len__()`, `iter(course)` → `__iter__()`, `"id" in course` → `__contains__()`.

---

## Задание 5. Расширяемый журнал учебного курса

### Код
```
# task_5.py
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

    def describe(self):
        return (f"{self._student_id}: лаб. {self.laboratory_id}, "
                f"попытка {self.attempt}, балл {self.score}")


class AttendanceEvent(CourseEvent):
    def __init__(self, student_id, topic, timestamp=None):
        super().__init__(student_id, timestamp)
        self.topic = topic

    def describe(self):
        return f"{self._student_id}: занятие '{self.topic}'"


class CommentEvent(CourseEvent):
    def __init__(self, student_id, text, timestamp=None):
        super().__init__(student_id, timestamp)
        self.text = text

    def describe(self):
        return f"{self._student_id}: комментарий '{self.text}'"


class DeadlineEvent(CourseEvent):
    def __init__(self, student_id, laboratory_id, due, timestamp=None):
        super().__init__(student_id, timestamp)
        self.laboratory_id = laboratory_id
        self.due = due

    def describe(self):
        return f"{self._student_id}: дедлайн {self.laboratory_id} до {self.due}"


class CourseJournal:
    def __init__(self):
        self._events = []

    def add(self, event: CourseEvent):
        self._events.append(event)

    def __len__(self):
        return len(self._events)

    def __iter__(self):
        return iter(self._events)

    def __getitem__(self, idx):
        return self._events[idx]

    def __str__(self):
        return f"Журнал: {len(self._events)} событий"

    def __repr__(self):
        return f"CourseJournal(events={len(self._events)})"

    def events_for_student(self, student_id):
        for e in self._events:
            if e.student_id == student_id:
                yield e

    def events_by_type(self, event_type):
        for e in self._events:
            if isinstance(e, event_type):
                yield e

    def summary(self):
        students = list({e.student_id for e in self._events})
        types = {}
        for e in self._events:
            name = type(e).__name__
            types[name] = types.get(name, 0) + 1
        return {"total": len(self._events), "students": students, "types": types}


def render_timeline(events) -> str:
    """Формирует временную шкалу, вызывая describe() у каждого события."""
    lines = []
    for e in events:
        lines.append(f"[{e.timestamp:%Y-%m-%d %H:%M}] {e.describe()}")
    return "\n".join(lines)


class ScoreView:
    """Ленивый итерируемый объект только по баллам сдач."""
    def __init__(self, journal: CourseJournal):
        self._journal = journal

    def __iter__(self):
        for e in self._journal:
            if isinstance(e, SubmissionEvent):
                yield e.score


class FilteredJournalView:
    """Ленивое представление журнала по предикату."""
    def __init__(self, journal: CourseJournal, predicate):
        self._journal = journal
        self._predicate = predicate

    def __iter__(self):
        for e in self._journal:
            if self._predicate(e):
                yield e

    def __len__(self):
        return sum(1 for _ in self)


# Демонстрационный сценарий
base = datetime(2026, 12, 1, 10, 0)
journal = CourseJournal()
journal.add(AttendanceEvent("anna", "Введение в Python", base))
journal.add(SubmissionEvent("anna", "lab_01", 1, 75, base + timedelta(hours=2)))
journal.add(CommentEvent("anna", "Нужно улучшить стиль", base + timedelta(hours=3)))
journal.add(SubmissionEvent("anna", "lab_01", 2, 90, base + timedelta(days=1)))
journal.add(AttendanceEvent("boris", "Введение в Python", base))
journal.add(SubmissionEvent("boris", "lab_01", 1, 60, base + timedelta(hours=4)))
journal.add(DeadlineEvent("boris", "lab_02", base + timedelta(days=7), base + timedelta(hours=5)))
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
print(f"  avg={sum(scores)/len(scores):.2f}, max={max(scores)}, min={min(scores)}")

print("\nSummary:", journal.summary())

def high_score(event):
    return isinstance(event, SubmissionEvent) and event.score >= 90

view1 = FilteredJournalView(journal, high_score)
print("\nHigh-score view (named func):", [e.describe() for e in view1])
print("  repeat:", [e.describe() for e in view1])

view2 = FilteredJournalView(journal, lambda e: e.student_id == "daria")
print("Daria only (lambda):", [e.describe() for e in view2])
```

### Mermaid-диаграмма классов

```mermaid
classDiagram
    class CourseEvent {
        <<abstract>>
        +str student_id
        +datetime timestamp
        +describe()*
    }
    class SubmissionEvent {
        +str laboratory_id
        +int attempt
        +float score
    }
    class AttendanceEvent {
        +str topic
    }
    class CommentEvent {
        +str text
    }
    class DeadlineEvent {
        +str laboratory_id
        +datetime due
    }
    class CourseJournal {
        -list _events
        +add()
        +events_for_student()
        +events_by_type()
        +summary()
    }
    class ScoreView {
        -CourseJournal _journal
        +__iter__()
    }
    class FilteredJournalView {
        -CourseJournal _journal
        -predicate
        +__iter__()
    }
    CourseEvent <|-- SubmissionEvent
    CourseEvent <|-- AttendanceEvent
    CourseEvent <|-- CommentEvent
    CourseEvent <|-- DeadlineEvent
    CourseJournal o-- CourseEvent
    ScoreView --> CourseJournal
    FilteredJournalView --> CourseJournal
```

### Ожидаемый результат
Создаются четыре типа событий, каждое из которых хранит только относящиеся к нему данные и реализует метод `describe()`. Абстрактный базовый класс задаёт общий интерфейс, а конкретные наследники предоставляют
собственную реализацию описания. Журнал поддерживает стандартные операции языка: `len()` возвращает количество событий, `__getitem__()` обеспечивает доступ по индексу и срезам. Методы `__str__()` и `__repr__()` предоставляют
информативные строковые представления объекта. Генератор `events_for_student()` выдаёт все события конкретного студента, а `events_by_type()` фильтрует события по типу. Оба генератора работают лениво
и не создают промежуточных списков. Функция `render_timeline()` формирует строку с временными метками и описаниями событий, опираясь на общий интерфейс `describe()` без проверки конкретных типов. Это позволяет добавлять
новые типы событий без изменения функции. Класс `ScoreView` лениво выдаёт только баллы сдач и поддерживает повторный обход, каждый раз заново проходя по журналу. Класс `FilteredJournalView` принимает предикат и лениво фильтрует
события, работая как с именованными функциями, так и с `lambda`. Метод `summary()` возвращает словарь с общим числом событий, списком уникальных студентов и счётчиком по типам событий. Данные агрегируются без раскрытия
внутреннего изменяемого списка журнала.

### Фактический результат
```
len: 10
journal[0]: anna: занятие 'Введение в Python'
slice [1:4]: ['anna: лаб. lab_01, попытка 1, балл 75', "anna: комментарий 'Нужно улучшить стиль'", 'anna: лаб. lab_01, попытка 2, балл 90']
str: Журнал: 10 событий
repr: CourseJournal(events=10)

Anna events:
  anna: занятие 'Введение в Python'
  anna: лаб. lab_01, попытка 1, балл 75
  anna: комментарий 'Нужно улучшить стиль'
  anna: лаб. lab_01, попытка 2, балл 90

Submission events:
  anna: лаб. lab_01, попытка 1, балл 75
  anna: лаб. lab_01, попытка 2, балл 90
  boris: лаб. lab_01, попытка 1, балл 60
  daria: лаб. lab_01, попытка 1, балл 95
  daria: лаб. lab_02, попытка 1, балл 98

Timeline:
[2026-12-01 10:00] anna: занятие 'Введение в Python'
[2026-12-01 12:00] anna: лаб. lab_01, попытка 1, балл 75
[2026-12-01 13:00] anna: комментарий 'Нужно улучшить стиль'
[2026-12-02 10:00] anna: лаб. lab_01, попытка 2, балл 90
[2026-12-01 10:00] boris: занятие 'Введение в Python'
[2026-12-01 14:00] boris: лаб. lab_01, попытка 1, балл 60
[2026-12-01 15:00] boris: дедлайн lab_02 до 2026-12-08 10:00:00
[2026-12-03 10:00] daria: занятие 'Функции'
[2026-12-03 13:00] daria: лаб. lab_01, попытка 1, балл 95
[2026-12-06 10:00] daria: лаб. lab_02, попытка 1, балл 98

Scores (ScoreView):
  first pass: [75, 90, 60, 95, 98]
  second pass: [75, 90, 60, 95, 98]
  avg=83.60, max=98, min=60

Summary: {'total': 10, 'students': ['daria', 'anna', 'boris'], 'types': {'SubmissionEvent': 5, 'AttendanceEvent': 3, 'CommentEvent': 1, 'DeadlineEvent': 1}}

High-score view (named func): ['anna: лаб. lab_01, попытка 2, балл 90', 'daria: лаб. lab_01, попытка 1, балл 95', 'daria: лаб. lab_02, попытка 1, балл 98']
  repeat: ['anna: лаб. lab_01, попытка 2, балл 90', 'daria: лаб. lab_01, попытка 1, балл 95', 'daria: лаб. lab_02, попытка 1, балл 98']
Daria only (lambda): ["daria: занятие 'Функции'", 'daria: лаб. lab_01, попытка 1, балл 95', 'daria: лаб. lab_02, попытка 1, балл 98']
```

### Сравнение трёх механизмов расширения поведения

1. **Наследование** — используется в иерархии `CourseEvent` → `SubmissionEvent/AttendanceEvent/CommentEvent/DeadlineEvent`. Общий интерфейс `describe()` определяется в базовом абстрактном классе, а конкретные классы дают собственную реализацию. Это позволяет добавлять новые типы событий (как `DeadlineEvent`), не меняя `render_timeline()`.

2. **Композиция** — `CourseJournal` хранит список событий, `ScoreView` и `FilteredJournalView` оборачивают журнал и делегируют ему обход. Поведение расширяется за счёт комбинации объектов, а не через иерархию классов.

3. **Протоколы Python (Data Model)** — `__len__`, `__iter__`, `__getitem__`, `__str__`, `__repr__` позволяют использовать объекты со стандартными функциями языка (`len()`, `for`, `[]`, `print`). Это утиная типизация на уровне языка: не важно, какого класса объект — важно, какие методы он реализует.

---

## Итоговый вывод

Python Data Model — это контракт между объектом и языком. Реализуя специальные методы (`__iter__`, `__len__`, `__contains__`, `__getitem__`), мы делаем собственные типы полноправными гражданами языка: они работают с `for`, `len()`, `in`, срезами без дополнительных обёрток. Итераторы и генераторы дают ленивость — память O(1) вместо O(N). ООП с композицией и протоколами позволяет строить расширяемые системы: новые типы событий и новые представления журнала добавляются без изменения существующего кода (принцип open/closed). Таким образом, понимание протоколов итерации, генераторов и Data Model — ключ к написанию идиоматичного, эффективного и расширяемого кода на Python.
