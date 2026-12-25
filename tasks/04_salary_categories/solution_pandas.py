"""
Задача 04: Категории зарплат (аналог LeetCode #1907).
Паттерн: явный список всех категорий + векторный подсчёт масок (без потери нулей).

Нюансы:
  1. Если сначала разметить колонку через np.select и сделать groupby().size(),
     категория с 0 человек исчезнет (пришлось бы дописывать .reindex(..., fill_value=0)).
     Прямое создание таблицы из 3 масок гарантирует все 3 строки даже при пустых группах.
  2. Сумма булевой маски (income < 20000).sum() считает True как 1, False как 0;
     NaN во всех сравнениях (<, between, >) даёт False — пропуски не попадут никуда.
  3. between(20000, 50000) по умолчанию включает обе границы (inclusive="both").
  4. int(...) переводит numpy.int64 в обычный Python int (аккуратнее в тестах).
"""

import pandas as pd


def solve(employees_income: pd.DataFrame) -> pd.DataFrame:
    income = employees_income["income"]

    result = pd.DataFrame(
        {
            "category": ["Низкая зарплата", "Средняя зарплата", "Высокая зарплата"],
            "count": [
                int((income < 20000).sum()),
                int(income.between(20000, 50000).sum()),
                int((income > 50000).sum()),
            ],
        }
    )
    return result.sort_values("count", ascending=False).reset_index(drop=True)


if __name__ == "__main__":
    sample = pd.DataFrame({"id": [1, 2, 3, 4], "income": [10000, 15000, 60000, 90000]})
    print(solve(sample))  # Ожидаем: Высокая (2), Низкая (2), Средняя (0)!
