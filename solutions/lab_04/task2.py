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

    def __iter__(self) -> StepRangeIterator:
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


if __name__ == "__main__":
    # Базовые случаи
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
    print(f"O(1) contains: {(t1 - t0) * 1000:.4f} ms")

    t0 = time.perf_counter()
    found = False
    for v in big:
        if v == 9_999_999:
            found = True
            break
    t1 = time.perf_counter()
    print(f"linear scan: {(t1 - t0) * 1000:.2f} ms, found={found}")
