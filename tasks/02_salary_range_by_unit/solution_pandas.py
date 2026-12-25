"""
Задача 02: Зарплатный диапазон по отделам.
Паттерн: фильтрация до groupby + именованная агрегация MIN/MAX.

Нюансы:
  1. merge с units не нужен — все нужные колонки (unit_id, salary, fired) уже в employees.
     (Если нужно отсеять битые unit_id, делаем inner merge с units[["id"]].)
  2. Фильтруем employees[employees["fired"] == 0] ДО groupby — меньше работы при агрегации.
  3. as_index=False оставляет unit_id обычной колонкой, а не прячет в индекс.
  4. Именованная агрегация min_salary=("salary", "min") сразу задаёт нужное имя столбца.
  5. Условие fired == 0 отсекает также NaN (если в данных бывают пропуски).
  6. MIN и MAX пропускают NaN в salary; если все значения в отделе NaN -> вернёт NaN.
"""

import pandas as pd


def solve(employees: pd.DataFrame) -> pd.DataFrame:
    return (
        employees[employees["fired"] == 0]
        .groupby("unit_id", as_index=False)
        .agg(
            min_salary=("salary", "min"),
            max_salary=("salary", "max"),
        )
        .sort_values("unit_id")
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    sample = pd.DataFrame(
        {
            "id": [1, 2, 3, 4, 5],
            "unit_id": [2, 1, 1, 2, 3],
            "salary": [80000, 180000, 310000, 10000, 95000],
            "fired": [0, 0, 0, 1, 0],
        }
    )
    print(solve(sample))  # Ожидаем: 1 (180000..310000), 2 (80000..80000), 3 (95000..95000)
