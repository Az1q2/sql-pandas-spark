"""
Задача 12: Скользящее среднее выручки за 7 дней (Rolling Average).
Условие: для каждого дня (dt) посчитать среднюю выручку (avg_7d) за окно
         из текущего дня и 6 предыдущих дней (до 7 строк), округлённую до 2 знаков.
Поля результата: dt, revenue, avg_7d.
Сортировка: dt ASC.

Паттерн: sort_values("dt") + .rolling(window=7, min_periods=1).mean().round(2).

Нюансы:
  1. Обязательная сортировка по "dt" ДО .rolling(): Pandas идёт по порядку строк.
  2. min_periods=1 позволяет считать среднее на первых 6 строках по фактическому числу дней
     (по умолчанию min_periods=7 вернул бы NaN для первых 6 дней!).
  3. Если в данных есть несколько групп (например, по магазинам), используют
     df.groupby("store_id")["revenue"].rolling(7, min_periods=1).mean().reset_index(level=0, drop=True).
"""

import pandas as pd


def solve(daily_revenue: pd.DataFrame) -> pd.DataFrame:
    df = daily_revenue[["dt", "revenue"]].copy()
    df["dt"] = pd.to_datetime(df["dt"])
    df = df.sort_values("dt").reset_index(drop=True)

    df["avg_7d"] = df["revenue"].rolling(window=7, min_periods=1).mean().round(2)
    return df


if __name__ == "__main__":
    sample_revenue = pd.DataFrame(
        {
            "dt": [
                "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04",
                "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08",
            ],
            "revenue": [10, 20, 30, 40, 50, 60, 70, 80],
        }
    )
    print(solve(sample_revenue))
    # Ожидаем avg_7d: [10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 50.0]
