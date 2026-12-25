"""
Задача 01: Бедный начальник (аналог LeetCode #181).
Паттерн: Self Join на 1 уровень (прямой начальник: e.chief_id = m.id).

Нюансы:
  1. Справа берём только ["id", "salary"], чтобы не тащить лишние копии name/department_id.
  2. Разные имена ключей -> left_on="chief_id", right_on="id" (не on=...).
  3. С обеих сторон есть salary -> задаём suffixes=("_emp", "_mgr") вместо дефолтных _x / _y.
  4. validate="many_to_one" защищает, если в id справа вдруг окажется дубль.
  5. dropna(subset=["id"]) на managers нужен на случай грязных данных: в Pandas merge
     иногда склеивает NaN == NaN (директор без chief_id не должен ни с кем совпасть).
  6. [["name"]] (двойные скобки) возвращает DataFrame, а не Series.
  7. Альтернатива без merge (короче и быстрее, т.к. нужна 1 колонка справа):
     boss_salary = employees["chief_id"].map(employees.set_index("id")["salary"])
     result = employees.loc[employees["salary"] > boss_salary, ["name"]]
"""

import pandas as pd


def solve(employees: pd.DataFrame) -> pd.DataFrame:
    managers = employees[["id", "salary"]].dropna(subset=["id"])

    merged = employees.merge(
        managers,
        left_on="chief_id",
        right_on="id",
        how="inner",
        suffixes=("_emp", "_mgr"),
        validate="many_to_one",
    )

    return merged.loc[merged["salary_emp"] > merged["salary_mgr"], ["name"]].copy()


if __name__ == "__main__":
    sample = pd.DataFrame(
        {
            "id": [1, 2, 3, 4],
            "department_id": [1, 1, 2, 1],
            "chief_id": [None, 1, 1, 2],
            "name": ["Boss", "Anna", "Ivan", "Olga"],
            "salary": [100, 120, 90, 130],
        }
    )
    print(solve(sample))  # Ожидаем: Anna, Olga
