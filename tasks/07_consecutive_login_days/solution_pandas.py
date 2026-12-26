"""
Задача 07: Клиенты, заходившие 3 и более дней подряд (Gaps & Islands).
Условие: вывести идентификаторы пользователей (user_id), у которых есть хотя бы одна
         серия из 3 или более КАЛЕНДАРНЫХ дней подряд с входом в приложение.
         Один пользователь может заходить несколько раз в день и иметь несколько таких серий —
         в результате каждый user_id должен встретиться один раз.
Поля результата: user_id.
Сортировка: user_id ASC.

Паттерн: Gaps & Islands — drop_duplicates + rn (по порядку дат) + (date - rn дней) + groupby.size().

Нюансы:
  1. pd.to_datetime(...) НЕ меняет колонку на месте — результат обязательно
     присваивать обратно: logins["login_date"] = pd.to_datetime(logins["login_date"]).
  2. Убираем дубли (user_id, login_date) ДО нумерации: иначе повторные входы в один
     день (как у user_id=3 с тремя входами 01.12) собьют rn и засчитаются за серию.
  3. Вычитать можно именно pd.to_timedelta(rn, unit="D"), а не просто число int.
     Альтернатива .rank(method="first", ascending=True) — сортировка + groupby("user_id").cumcount() + 1.
  4. Если у пользователя несколько длинных серий (user_id=4: 01–04 и 06–08),
     после фильтрации size >= 3 обязательно нужен .drop_duplicates().
  5. .copy() после drop_duplicates избавляет от SettingWithCopyWarning.
"""

import pandas as pd


def solve(logins: pd.DataFrame) -> pd.DataFrame:
    df = logins.drop_duplicates(subset=["user_id", "login_date"]).copy()
    df["login_date"] = pd.to_datetime(df["login_date"])

    rn = df.groupby("user_id")["login_date"].rank(method="first", ascending=True)
    df["grp"] = df["login_date"] - pd.to_timedelta(rn, unit="D")

    streaks = df.groupby(["user_id", "grp"], as_index=False).size()
    return (
        streaks.loc[streaks["size"] >= 3, ["user_id"]]
        .drop_duplicates()
        .sort_values("user_id")
        .reset_index(drop=True)
    )

if __name__ == "__main__":
    sample_logins = pd.DataFrame(
        {
            "user_id": [1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5],
            "login_date": [
                "2026-12-01", "2026-12-02", "2026-12-02", "2026-12-03",
                "2026-12-01", "2026-12-02", "2026-12-04", "2026-12-05",
                "2026-12-01", "2026-12-01", "2026-12-01",
                "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04",
                "2026-12-06", "2026-12-07", "2026-12-08",
                "2026-12-10", "2026-12-12", "2026-12-13",
            ],
        }
    )
    print(solve(sample_logins))
    # Ожидаем:
    #   user_id
    #   1
    #   4
