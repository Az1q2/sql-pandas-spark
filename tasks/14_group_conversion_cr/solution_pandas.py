"""
Задача 14: Конверсия пользователя vs конверсия его группы (A/B-метрики).
Условие: посчитать user_cr (NULL/NA при sessions = 0), group_cr (сумма/сумма, не среднее долей!)
         и флаг is_above_group_cr (user_cr > group_cr, либо NA при sessions = 0).
Поля результата: user_id, ab_group, user_cr, group_cr, is_above_group_cr.
Сортировка: user_id ASC.

Паттерн: groupby.agg(sum) + .where(s > 0) + .div() + .map() + сравнение до round(4).

Нюансы:
  1. Групповой CR считается как sum(conversions) / sum(sessions), а не mean(user_cr).
  2. .where(sessions > 0) подставляет NaN вместо 0 — деление даёт NaN/NA вместо inf.
  3. .astype("Float64") (nullable float) + .gt(...) сохраняет <NA> для user_id=2 (sessions=0);
     если нужен строго False вместо <NA>, добавляют .fillna(False).
  4. .map(group_cr) подтягивает одну колонку по ключу без merge (как ВПР).
  5. Сначала сравниваем неокруглённые значения, и только потом делаем .round(4).
"""

import pandas as pd


def solve(ab_log: pd.DataFrame) -> pd.DataFrame:
    df = ab_log[["user_id", "ab_group", "sessions", "conversions"]].copy()

    user_denom = df["sessions"].where(df["sessions"] > 0)
    user_cr = df["conversions"].div(user_denom).astype("Float64")

    group_totals = df.groupby("ab_group", as_index=False).agg(
        sessions=("sessions", "sum"),
        conversions=("conversions", "sum"),
    )
    group_denom = group_totals["sessions"].where(group_totals["sessions"] > 0)
    group_totals["group_cr"] = group_totals["conversions"].div(group_denom).astype("Float64")

    group_cr_map = group_totals.set_index("ab_group")["group_cr"]
    group_cr = df["ab_group"].map(group_cr_map).astype("Float64")

    df["user_cr"] = user_cr.round(4)
    df["group_cr"] = group_cr.round(4)
    df["is_above_group_cr"] = user_cr.gt(group_cr)

    return (
        df[["user_id", "ab_group", "user_cr", "group_cr", "is_above_group_cr"]]
        .sort_values("user_id")
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    sample_log = pd.DataFrame(
        {
            "user_id": [1, 2, 3, 4, 5],
            "ab_group": ["A", "A", "A", "B", "B"],
            "sessions": [100, 0, 1, 50, 50],
            "conversions": [10, 0, 1, 10, 5],
        }
    )
    print(solve(sample_log))
    # Ожидаем group_cr: [0.1089, 0.1089, 0.1089, 0.15, 0.15]
    # Ожидаем is_above_group_cr: [False, <NA>, True, True, False]
