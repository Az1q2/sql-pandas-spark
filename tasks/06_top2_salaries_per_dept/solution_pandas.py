"""
Задача 06: Топ-2 уникальных зарплат в каждом отделе (аналог LeetCode #185).
Условие: вывести всех сотрудников, чья зарплата входит в топ-2 УНИКАЛЬНЫХ зарплат
         своего отдела. При ничьей на 1-м или 2-м месте выводим ВСЕХ.
Поля результата: department, employee, salary.
Сортировка: department ASC, salary DESC, employee ASC.

Паттерн: merge справочника + groupby(...).rank(method="dense") + фильтр + sort_values.

Нюансы:
  1. Почему нельзя прицепить .groupby(...) прямо к .merge(...) в одной строке для фильтрации:
     .groupby("dept_id")["salary"].rank(...) возвращает Series рангов той же длины,
     а не DataFrame. Поэтому сначала сохраняем merged, а ранг пишем в новую колонку.
  2. method="dense" — точный аналог DENSE_RANK():
     "min" соответствует RANK() (пропускает 2 после ничьей 1, 1),
     "first" — ROW_NUMBER() (нумерует подряд по порядку строк).
  3. Группируем по dept_id, а не по name_dep:
     разные отделы могут иметь одинаковое название.
  4. NaN в salary: по умолчанию у .rank() стоит na_option="keep", поэтому NaN получает
     ранг NaN и сам отсеется условием <= 2 (аналог NULLS LAST в SQL).
  5. validate="many_to_one" ловит случайные дубли id в departments до того, как они раздуют строки.
  6. .reset_index(drop=True) сбрасывает старые индексы после фильтра и сортировки.
"""

import pandas as pd


def solve(departments: pd.DataFrame, employees: pd.DataFrame) -> pd.DataFrame:
    merged = employees.merge(
        departments[["id", "name"]],
        left_on="dept_id",
        right_on="id",
        how="inner",
        suffixes=("_emp", "_dep"),
        validate="many_to_one",
    )

    merged['rnk'] = merged.groupby('dept_id')['salary'].rank(
        method='dense',
        ascending=False
    )

    return (
        merged.loc[merged['rnk'] <= 2, ['name_dep', 'name_emp', 'salary']]
        .rename(columns={'name_dep': 'department', 'name_emp': 'employee'})
        .sort_values(by=['department', 'salary', 'employee'], ascending=[True, False, True])
        .reset_index(drop=True)
    )

if __name__ == "__main__":
    sample_departments = pd.DataFrame(
        {
            "id": [1, 2],
            "name": ["Аналитика", "Разработка"],
        }
    )
    sample_employees = pd.DataFrame(
        {
            "id": [1, 2, 3, 4, 5, 6, 7],
            "name": ["Анна", "Иван", "Ольга", "Пётр", "Мария", "Сергей", "Дмитрий"],
            "salary": [200000, 200000, 150000, 120000, 250000, 180000, 180000],
            "dept_id": [1, 1, 1, 1, 2, 2, 2],
        }
    )
    print(solve(sample_departments, sample_employees))
    # Ожидаем:
    #   Аналитика  | Анна    | 200000
    #   Аналитика  | Иван    | 200000
    #   Аналитика  | Ольга   | 150000
    #   Разработка | Мария   | 250000
    #   Разработка | Дмитрий | 180000
    #   Разработка | Сергей  | 180000
