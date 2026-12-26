"""
Задача 08: Сессии пользователя (сессионизация событий).
Условие: пронумеровать сессии для КАЖДОГО пользователя (user_id), начиная с 1.
         Событие начинает НОВУЮ сессию, если оно первое у пользователя или
         если с ПРЕДЫДУЩЕГО события этого же пользователя прошло СТРОГО БОЛЬШЕ 30 минут.
         Если прошло ровно 30 минут — это всё ещё ТА ЖЕ сессия.
Поля результата: event_id, user_id, event_ts, session_num.
Сортировка: user_id ASC, event_ts ASC, event_id ASC.

Паттерн: sort_values + groupby.diff() + флаг 1/0 + groupby.cumsum().

Нюансы:
  1. Обязательная сортировка по ["user_id", "event_ts", "event_id"] ДО .diff() и .cumsum():
     в отличие от окна в SQL, Pandas считает разницу и накопление просто по порядку строк.
  2. pd.to_datetime(...) обязательно присваивать обратно в df["event_ts"], иначе вычитание
     строк не сработает.
  3. Для первого события каждого пользователя .diff() возвращает NaT;
     условие gap.isna() | (gap > pd.Timedelta(minutes=30)) переводит его в 1,
     чтобы нумерация сессий начиналась с 1, а не с 0.
  4. Строгое '>' оставляет событие с паузой ровно 30 минут (10:20 -> 10:50) в той же сессии.
  5. Альтернатива .diff(): df["event_ts"] - df.groupby("user_id")["event_ts"].shift(1).
  6. .reset_index(drop=True) после сортировки сохраняет индексы 0..N-1.
"""

import pandas as pd


def solve(events: pd.DataFrame) -> pd.DataFrame:
    df = events[["event_id", "user_id", "event_ts"]].copy()
    df["event_ts"] = pd.to_datetime(df["event_ts"])
    df = df.sort_values(["user_id", "event_ts", "event_id"]).reset_index(drop=True)

    gap = df.groupby("user_id")["event_ts"].diff()
    df["is_new"] = (gap.isna() | (gap > pd.Timedelta(minutes=30))).astype(int)
    df["session_num"] = df.groupby("user_id")["is_new"].cumsum()

    return df[["event_id", "user_id", "event_ts", "session_num"]]


if __name__ == "__main__":
    sample_events = pd.DataFrame(
        {
            "event_id": [1, 2, 3, 4, 5, 6, 7, 8],
            "user_id": [1, 1, 1, 1, 1, 2, 2, 2],
            "event_ts": [
                "2026-12-01 10:00:00",
                "2026-12-01 10:20:00",
                "2026-12-01 10:50:00",
                "2026-12-01 11:25:00",
                "2026-12-01 11:40:00",
                "2026-12-01 12:00:00",
                "2026-12-01 14:00:00",
                "2026-12-01 15:00:00",
            ],
        }
    )
    print(solve(sample_events))
    # Ожидаем session_num: [1, 1, 1, 2, 2, 1, 2, 3]
