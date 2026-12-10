from collections import deque
import tracemalloc


def read_measurements(lines):
    for line in lines:
        s = line.strip()
        if s:
            yield float(s)


def filter_range(values, minimum: float, maximum: float):
    for v in values:
        if minimum <= v <= maximum:
            yield v


def moving_average(values, window_size: int):
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным")
    window = deque(maxlen=window_size)
    for v in values:
        window.append(v)
        if len(window) == window_size:
            yield sum(window) / window_size


def take(n: int, iterable):
    it = iter(iterable)
    for _ in range(n):
        try:
            yield next(it)
        except StopIteration:
            break


def drop(n: int, iterable):
    it = iter(iterable)
    for _ in range(n):
        try:
            next(it)
        except StopIteration:
            return
    yield from it


def batch(iterable, size: int):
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


if __name__ == "__main__":
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]

    # Конвейер
    pipeline = moving_average(
        filter_range(read_measurements(raw_lines), 9.0, 15.0), 2
    )
    print("first two via next():")
    print(next(pipeline))
    print(next(pipeline))
    print("rest as list:", list(pipeline))
    print("exhausted again:", list(pipeline))

    pipeline2 = moving_average(
        filter_range(read_measurements(raw_lines), 9.0, 15.0), 2
    )
    print("new pipeline:", list(pipeline2))

    # Включения и генераторные выражения
    squares_even = [x * x for x in range(1, 21) if x % 2 == 0]
    lengths = {len(s) for s in raw_lines if s.strip()}
    sq_dict = {x: x * x for x in range(1, 11)}
    sum_sq_gen = sum(x * x for x in range(1, 1_000_001))

    print("squares even:", squares_even)
    print("lengths set:", sorted(lengths))
    print("dict sample:", {k: sq_dict[k] for k in (1, 5, 10)})
    print("sum of squares:", sum_sq_gen)

    # take/drop/batch
    pipeline3 = moving_average(
        filter_range(read_measurements(raw_lines), 9.0, 15.0), 2
    )
    print("take 2:", list(take(2, pipeline3)))

    pipeline4 = moving_average(
        filter_range(read_measurements(raw_lines), 9.0, 15.0), 2
    )
    print("drop 1 then batch 2:", list(batch(2, drop(1, pipeline4))))

    # Сравнение памяти
    N = 100_000

    def data_source():
        for i in range(N):
            yield float(i)

    tracemalloc.start()
    _ = list(take(10, moving_average(filter_range(data_source(), 0, N), 3)))
    _, peak_lazy = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    tracemalloc.start()
    eager = list(data_source())
    eager = [x for x in eager if 0 <= x <= N]
    eager = [sum(eager[i:i + 3]) / 3 for i in range(len(eager) - 2)]
    _ = eager[:10]
    _, peak_eager = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(f"lazy peak memory: {peak_lazy / 1024:.1f} KB")
    print(f"eager peak memory: {peak_eager / 1024:.1f} KB")
    print(f"speedup: {peak_eager / peak_lazy:.1f}x")
