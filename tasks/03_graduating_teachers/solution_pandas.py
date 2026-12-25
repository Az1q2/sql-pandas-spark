"""
Задача 03: Преподаватели выпускных классов (аналог LeetCode #1045).
Паттерн: фильтрация по справочнику + groupby().nunique() == total.

Нюансы:
  1. str.startswith("11", na=False) безопасен при NaN в class["name"]
     (без na=False маска вернёт NaN и loc упадёт с ValueError).
  2. total_c11 считаем динамически через .nunique() — без хардкода числа 3
     и с защитой от возможных дублей id в class.
  3. Если 11-х классов нет (total_c11 == 0), возвращаем пустой DataFrame со столбцом teacher.
  4. .isin(c11_ids) заменяет merge: из class не нужны дополнительные колонки.
  5. Используем .nunique(), а не .count(): считаем разные 11-е классы, а не число уроков!
  6. .loc[..., ["teacher"]] (двойные скобки) возвращает DataFrame, а не Series.
"""

import pandas as pd


def solve(classes: pd.DataFrame, schedule: pd.DataFrame) -> pd.DataFrame:
    c11_ids = classes.loc[classes["name"].str.startswith("11", na=False), "id"].dropna()
    total_c11 = c11_ids.nunique()
    if total_c11 == 0:
        return schedule.iloc[0:0][["teacher"]].copy()

    counts = (
        schedule[schedule["class"].isin(c11_ids)]
        .groupby("teacher", as_index=False)["class"]
        .nunique()
    )
    return counts.loc[counts["class"] == total_c11, ["teacher"]].reset_index(drop=True)


if __name__ == "__main__":
    sample_classes = pd.DataFrame(
        {"id": [1, 2, 3, 4], "name": ["11А", "11Б", "11В", "10А"]}
    )
    sample_schedule = pd.DataFrame(
        {
            "teacher": [2, 2, 2, 2, 5, 5, 5, 7, 7, 7, 7],
            "class": [1, 2, 3, 1, 1, 1, 1, 1, 2, 3, 4],
        }
    )
    print(solve(sample_classes, sample_schedule))  # Ожидаем: 2, 7 (учитель 5 вёл только 11А!)
