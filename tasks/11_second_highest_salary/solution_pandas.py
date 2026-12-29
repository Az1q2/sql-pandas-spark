"""
Задача 11: Вторая по величине уникальная зарплата (аналог LeetCode #176).
Условие: вывести ВТОРУЮ по величине УНИКАЛЬНУЮ зарплату в таблице employees.
         Если её нет — вернуть ОДНУ строку со значением None / NaN (не пустой DataFrame!).
Поля результата: second_highest_salary.

Паттерн: dropna() + drop_duplicates() + sort_values(ascending=False) + возврат 1 строки (None если нет).

Нюансы:
  1. .dropna() убирает NaN ДО сортировки/позиционного выбора (аналог NULLS LAST в SQL),
     иначе при наличии пропуска ответ мог бы сдвинуться.
  2. .drop_duplicates() оставляет только уникальные зарплаты (как DENSE_RANK / DISTINCT).
  3. Если уникальных зарплат < 2 (Пример 2: [200000]), явно кладём None в DataFrame из 1 строки,
     а не возвращаем пустой DataFrame.
"""

import pandas as pd


def solve(employees: pd.DataFrame) -> pd.DataFrame:
    unique_salaries = (
        employees["salary"]
        .dropna()
        .drop_duplicates()
        .sort_values(ascending=False)
    )
    second = unique_salaries.iloc[1] if len(unique_salaries) >= 2 else None
    return pd.DataFrame({"second_highest_salary": [second]})


if __name__ == "__main__":
    sample_1 = pd.DataFrame({"id": [1, 2, 3, 4], "salary": [200000, 200000, 150000, 100000]})
    sample_2 = pd.DataFrame({"id": [1, 2], "salary": [200000, 200000]})
    print(solve(sample_1))  # 150000
    print(solve(sample_2))  # NaN / None (1 строка!)
