def consume(iterable) -> list:
    it = iter(iterable)
    result = []
    while True:
        try:
            result.append(next(it))
        except StopIteration:
            break
    return result


def my_enumerate(iterable, start: int = 0):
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


if __name__ == "__main__":
    # 1.1 Исследование iter() и next()
    values = [10, 20, 30]
    iterator = iter(values)
    print("iterator is values:", iterator is values)
    print("iter(iterator) is iterator:", iter(iterator) is iterator)
    print(next(iterator))
    print(next(iterator))
    print(next(iterator))
    # print(next(iterator))
    # StopIteration

    # 1.2 Функция consume() на разных типах
    print("list:", consume([1, 2, 3]))
    print("tuple:", consume((10, 20)))
    print("str:", consume("abc"))
    print("range:", consume(range(4)))

    it = iter([1, 2, 3, 4])
    next(it); next(it)
    print("partial iterator:", consume(it))

    # 1.3 Повторный обход
    lst = [1, 2, 3]
    print("repeat list:", consume(lst), consume(lst))
    it2 = iter(lst)
    consume(it2)
    print("repeat iterator:", consume(it2))

    # 1.4 Собственные enumerate и zip
    print("enumerate:", list(my_enumerate(["a", "b", "c"], start=1)))
    print("zip:", list(my_zip("abc", [1, 2, 3, 4])))
    print("zip with range:", list(my_zip(range(3), "xy")))

    def gen():
        yield 10; yield 20
    print("zip+gen:", list(my_zip(gen(), ["x", "y"])))
