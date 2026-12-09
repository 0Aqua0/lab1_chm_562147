from time import perf_counter



#4
def count_naive(a, b, c):
    total = 0
    for y in range(b):
        value = 1
        for i in range(y):
            value = (value * a) % b
        if value == c:
            total += 1
    return total

def count_fastpow(a, b, c):
    total = 0
    for y in range(b):
        if pow(a, y, b) == c:
            total += 1
    return total

def count_iter(a, b, c):
    total = 0
    value = 1
    for y in range(b):
        if value == c:
            total += 1
        value = (value * a) % b
    return total


#6.1
def check_three_functions():
    print("Проверочная таблица")
    examples = [
        (2, 7, 4),
        (2, 7, 3),
        (3, 11, 1),
        (0, 7, 0),
        (0, 7, 1)
    ]
    print("a b c | naive fastpow iter")
    for a, b, c in examples:
        res1 = count_naive(a, b, c)
        res2 = count_fastpow(a, b, c)
        res3 = count_iter(a, b, c)
        print(a, b, c, "|", res1, res2, res3)


#6.2
def measure_full_range():
    print("\nЗамеры времени")
    print("a = 2, c = 1")
    results = []
    for b in [100, 300, 1000, 3000, 10000]:
        row = [b]
        for function in [count_naive, count_fastpow, count_iter]:
            start = perf_counter()
            function(2, b, 1)
            row.append(perf_counter() - start)
        results.append(row)
        print(b, "|", round(row[1], 6), "|", round(row[2], 6), "|", round(row[3], 6))
    last = results[-1]
    ratio = last[1] / last[3]
    print("Во сколько раз naive медленнее iter при b=10000:", round(ratio, 2))
    # count_naive имеет квадратичный рост: при увеличении b в 10 раз время приблизительно увеличивается в 100 раз.
    estimate_100000 = last[1] * 100
    print("Оценка naive при b=100000:", round(estimate_100000, 6), "секунд")


#7.1
def make_counts(b):
    all_counts = {}
    for a in range(b):
        values = [0] * b
        val = 1
        for y in range(b):
            values[val] += 1
            val = (val * a) % b
        all_counts[a, b] = values
    return all_counts

def get_N(a, b, c, cache):
    if (a, b) not in cache:
        cache.update(make_counts(b))
    return cache[a, b][c]

def make_perturbations(a, b, c):
    result = []
    result.append(((a - 1) % b, b, c, "a - 1"))
    result.append(((a + 1) % b, b, c, "a + 1"))
    result.append((a, b, (c - 1) % b, "c - 1"))
    result.append((a, b, (c + 1) % b, "c + 1"))
    b1 = b - 1
    if b1 >= 2:
        result.append((a % b1, b1, c % b1, "b - 1"))
    b2 = b + 1
    result.append((a % b2, b2, c % b2, "b + 1"))
    return result

def calculate_sensitivity(a, b, c, cache):
    n = get_N(a, b, c, cache)
    values = []
    for ap, bp, cp, name in make_perturbations(a, b, c):
        np = get_N(ap, bp, cp, cache)
        da = abs(ap - a) / max(abs(a), 1)
        db = abs(bp - b) / max(abs(b), 1)
        dc = abs(cp - c) / max(abs(c), 1)
        parameter_change = max(da, db, dc)
        if parameter_change == 0:
            continue
        answer_change = abs(np - n) / max(n, 1)
        sensitivity = answer_change / parameter_change
        values.append((sensitivity, name, ap, bp, cp, np))
    if len(values) == 0:
        return 0, []
    maximum = max(values, key=lambda x: x[0])[0]
    return maximum, values

#7.2.1-7.2.2
def print_tables():
    print("\nТаблицы для всех возмущений")
    cache = {}
    for b in [7, 11, 13, 17]:
        for a in [2, 3, 5]:
            print("a =", a, ", b =", b)
            print("c | N | c+1 | a-1 | a+1 | b-1 | b+1")
            for c in range(b):
                n = get_N(a, b, c, cache)

                nc1 = get_N(a, b, (c + 1) % b, cache)
                #nc2 = get_N(a, b, (c - 1) % b, cache)

                na1 = get_N((a - 1) % b, b, c, cache)
                na2 = get_N((a + 1) % b, b, c, cache)

                bm = b - 1
                nb1 = get_N(a % bm, bm, c % bm, cache)

                bp = b + 1
                nb2 = get_N(a % bp, bp, c % bp, cache)

                print(c, "|", n, "|", nc1, "|", na1, "|", na2, "|", nb1, "|", nb2)

    print("Примеры скачков при изменении c на 1:")
    examples = [(2, 7, 0), (2, 7, 1), (2, 7, 2)]
    for a, b, c in examples:
        n1 = get_N(a, b, c, cache)
        n2 = get_N(a, b, (c + 1) % b, cache)
        print((a, b, c), ":", n1, "-->", n2)

#7.2.3
def ten_points_kappa():
    print("\nКаппа для 10 точек")
    cache = {}
    points = [(2, 7, 4), (2, 7, 3), (3, 11, 1), (0, 7, 0), (0, 7, 1),(10, 49, 0), (1, 4, 3), (2, 13, 1), (5, 17, 0), (3, 17, 7)]
    for a, b, c in points:
        n = get_N(a, b, c, cache)
        kappa, details = calculate_sensitivity(a, b, c, cache)
        worst = max(details, key=lambda x: x[0])
        print((a, b, c), "N =", n, "kappa =", round(kappa, 6), "worst =", worst[1], "p' =", (worst[2], worst[3], worst[4]), "N' =", worst[5])

#7.2.4
def zero_to_positive_examples():
    print("\nПереходы N=0 --> N>0")
    cache = {}
    examples = [(1, 2, 0, "a - 1"), (0, 3, 2, "a - 1"), (0, 4, 2, "c - 1")]
    for a, b, c, required_change in examples:
        n = get_N(a, b, c, cache)
        chosen = None
        for item in make_perturbations(a, b, c):
            ap, bp, cp, name = item
            if name == required_change:
                chosen = item
                break
        ap, bp, cp, name = chosen
        np = get_N(ap, bp, cp, cache)
        da = abs(ap - a) / max(abs(a), 1)
        db = abs(bp - b) / max(abs(b), 1)
        dc = abs(cp - c) / max(abs(c), 1)
        parameter_change = max(da, db, dc)
        regularized = (abs(np - n) / max(n, 1)) / parameter_change
        print("p =", (a, b, c), "p' =", (ap, bp, cp))
        print("N(p) =", n, "N(p') =", np)
        print("Строгая относительная чувствительность: +inf,")
        print("так как N(p)=0 и в знаменателе относительного изменения ответа ноль.")
        print("Регуляризованная чувствительность =", regularized)

#7.2.5
def mini_research():
    print("\nМини исследование")
    cache = {}
    zero_count = 0
    two_or_more_count = 0
    total_points = 0
    max_kappa = -1
    max_point = None
    stable_point = None
    fraction_by_b = []
    for b in range(2, 51):
        changed_points = 0
        for a in range(b):
            values = get_N(a, b, 0, cache)
            for c in range(b):
                n = get_N(a, b, c, cache)
                total_points += 1
                if n == 0:
                    zero_count += 1
                if n >= 2:
                    two_or_more_count += 1
                kappa, details = calculate_sensitivity(a, b, c, cache)
                if kappa > max_kappa:
                    max_kappa = kappa
                    max_point = (a, b, c)
                if any(item[5] != n for item in details):
                    changed_points += 1
                elif stable_point is None:
                    stable_point = (a, b, c)
        fraction = changed_points / (b * b)
        fraction_by_b.append((b, fraction))
    print("Всего точек =", total_points)
    print("Точек с N=0 =", zero_count)
    print("Точек с N>=2 =", two_or_more_count)
    print("Максимальная kappa =", max_kappa)
    print("Точка максимума =", max_point)
    print("Пример устойчивой точки =", stable_point)
    print("Доля точек с изменением N хотя бы при одном из шести возмущений:")
    for b, fraction in fraction_by_b:
        print("b =", b, "доля =", round(fraction, 6))

    histogram = {}
    for b in range(2, 51):
        for a in range(b):
            values = cache[a, b]
            for n in values:
                histogram[n] = histogram.get(n, 0) + 1
    print("Данные для гистограммы распределения N:")
    for n in sorted(histogram):
        print("N =", n, "количество =", histogram[n])

#8.1
def Y(b, k=500):
    if b < 2 or k < 1:
        raise ValueError("Нужно b >= 2 и k >= 1")
    if k == 1:
        return [0]
    values = set()
    for i in range(k):
        y = (i * (b - 1)) // (k - 1)
        values.add(y)
    return sorted(values)

#8.2
def count_sp_naive(a, b, c, k=500):
    total = 0
    for y in Y(b, k):
        r = 1
        for i in range(y):
            r = (r * a) % b
        if r == c:
            total += 1
    return total

def count_sp_fastpow(a, b, c, k=500):
    total = 0
    for y in Y(b, k):
        if pow(a, y, b) == c:
            total += 1
    return total

def count_sp_iter(a, b, c, k=500):
    selected = set(Y(b, k))
    total = 0
    r = 1
    for y in range(b):
        if y in selected and r == c:
            total += 1
        r = (r * a) % b
    return total

#8.3.1
def check_sparse_functions():
    print("\nПроверка рязряженных функций")
    tests = [(7, 0, 0), (7, 2, 1), (11, 0, 0), (11, 2, 1), (101, 0, 0), (101, 2, 1), (1000, 0, 0), (1000, 2, 1), (10000, 3, 9999), (100000, 99999, 1)]
    for b, a, c in tests:
        n1 = count_sp_naive(a, b, c)
        n2 = count_sp_fastpow(a, b, c)
        n3 = count_sp_iter(a, b, c)
        print("a,b,c =", (a, b, c), "answers =", n1, n2, n3)
        if not (n1 == n2 == n3):
            print("ОШИБКА: ответы не совпадают!")

#8.3.2
def sparse_time_experiments():
    print("\nЗамер времени для разряженных моделей")
    print("b | naive | fastpow | iter")
    fast_times = {}
    for b in [10**3, 10**5, 10**7, 10**9, 10**12, 10**15]:
        start = perf_counter()
        count_sp_fastpow(2, b, 1)
        fast_times[b] = perf_counter() - start
    naive_measured = {}
    for b in [10**3, 10**5]:
        start = perf_counter()
        count_sp_naive(2, b, 1)
        naive_measured[b] = perf_counter() - start
    iter_measured = {}
    for b in [10**3, 10**5, 10**7]:
        start = perf_counter()
        count_sp_iter(2, b, 1)
        iter_measured[b] = perf_counter() - start
    naive_base = naive_measured[10**5]
    iter_base = iter_measured[10**7]
    for b in [10**3, 10**5, 10**7, 10**9, 10**12, 10**15]:
        if b in naive_measured:
            naive_text = str(round(naive_measured[b], 6)) + " (замер)"
        else:
            estimate = naive_base * b / 10**5
            naive_text = str(round(estimate, 2)) + " (оценка; НЕ ВЫПОЛНЯТЬ)"
        if b in iter_measured:
            iter_text = str(round(iter_measured[b], 6)) + " (замер)"
        else:
            estimate = iter_base * b / 10**7
            if estimate > 60:
                iter_text = str(round(estimate, 1)) + " (оценка; НЕ ВЫПОЛНЯТЬ)"
            else:
                iter_text = str(round(estimate, 2)) + " (оценка)"
        print(b, "|", naive_text, "|", round(fast_times[b], 6), "(замер) |", iter_text)

#8.3.3
def sparse_sensitivity_large_b():
    print("\nЧувствительность на разряженной модели")
    for b in [10**6, 10**9, 10**12]:
        a = 2
        c = 1
        n = count_sp_fastpow(a, b, c)
        values = []
        for ap, bp, cp, label in make_perturbations(a, b, c):
            np = count_sp_fastpow(ap, bp, cp)
            da = abs(ap - a) / max(abs(a), 1)
            db = abs(bp - b) / max(abs(b), 1)
            dc = abs(cp - c) / max(abs(c), 1)
            parameter_change = max(da, db, dc)
            if parameter_change > 0:
                s = (abs(np - n) / max(n, 1)) / parameter_change
                values.append((s, label, np))
        kappa = max(item[0] for item in values)
        print("b =", b, "N_sp =", n, "kappa =", kappa)
        for item in values:
            print(" ", item[1], "N' =", item[2], "S =", item[0])

#Запуски всех исследований
#check_three_functions()
#measure_full_range()
#print_tables()
#ten_points_kappa()
#zero_to_positive_examples()
#mini_research()
#check_sparse_functions()
#sparse_time_experiments()
#sparse_sensitivity_large_b()