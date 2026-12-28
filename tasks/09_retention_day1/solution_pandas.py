"""
Задача 09: Retention Day-1 по когортам регистрации.
Условие: для каждой даты регистрации (reg_date) посчитать cohort_size,
         retained_d1 (вернулись ровно на reg_date + 1) и retention_d1_pct (округление до 2 знаков).
Поля результата: reg_date, cohort_size, retained_d1, retention_d1_pct.
Сортировка: reg_date ASC.

Паттерн: дедупликация activity до merge + расчёт d1_date + LEFT merge + groupby.agg(nunique/count).

Нюансы:
  1. Убираем дубли (user_id, activity_date) ДО merge: так один вход в день D+1
     не раздувает строки после join, и validate="many_to_one" подтверждает отсутствие дублей справа.
  2. Добавляем колонку d1_date = reg_date + pd.Timedelta(days=1) и мержим по паре
     ["user_id", "d1_date"] == ["user_id", "activity_date"] с how="left" (аналог условия в ON).
  3. Переименовываем flag/маркер (act_date) — после left merge у невернувшихся там NaT,
     поэтому agg("count") считает только вернувшихся (NaT игнорируется, как COUNT(a.user_id)).
  4. На всякий случай проверяем тип float: в Python 3 обычное деление `/` уже дробное
     (в отличие от PostgreSQL), затем умножаем на 100 и округляем .round(2).
"""

import pandas as pd


def solve(registrations: pd.DataFrame, activity: pd.DataFrame) -> pd.DataFrame:
    regs = registrations[["user_id", "reg_date"]].copy()
    regs["reg_date"] = pd.to_datetime(regs["reg_date"])
    regs["d1_date"] = regs["reg_date"] + pd.Timedelta(days=1)

    act = activity[["user_id", "activity_date"]].drop_duplicates().copy()
    act["activity_date"] = pd.to_datetime(act["activity_date"])

    merged = regs.merge(
        act,
        left_on=["user_id", "d1_date"],
        right_on=["user_id", "activity_date"],
        how="left",
        validate="many_to_one",
    )

    result = merged.groupby("reg_date", as_index=False).agg(
        cohort_size=("user_id", "nunique"),
        retained_d1=("activity_date", "count"),
    )
    result["retention_d1_pct"] = (
        100.0 * result["retained_d1"] / result["cohort_size"]
    ).round(2)

    return result.sort_values("reg_date").reset_index(drop=True)


if __name__ == "__main__":
    sample_registrations = pd.DataFrame(
        {
            "user_id": [1, 2, 3, 4, 5],
            "reg_date": ["2026-12-01", "2026-12-01", "2026-12-01", "2026-12-02", "2026-12-02"],
        }
    )
    sample_activity = pd.DataFrame(
        {
            "user_id": [1, 1, 1, 2, 2, 4, 4, 5],
            "activity_date": [
                "2026-12-01", "2026-12-02", "2026-12-02",
                "2026-12-01", "2026-12-03",
                "2026-12-02", "2026-12-03",
                "2026-12-02",
            ],
        }
    )
    print(solve(sample_registrations, sample_activity))
    # Ожидаем:
    #   2026-12-01 | 3 | 1 | 33.33
    #   2026-12-02 | 2 | 1 | 50.00
