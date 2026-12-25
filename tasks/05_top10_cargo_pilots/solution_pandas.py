"""
Задача 05: ТОП-10 капитанов грузовых авиаперевозок.
Паттерн: ранняя фильтрация + подсчёт по ID до merge + сортировка по 2 ключам + head(10).

Нюансы:
  1. Сначала отбираем cargo plane_id и рейсы 2022 года через полуоткрытый интервал
     [2022-01-01, 2023-01-01) — не теряем хвост 31 декабря с временем > 00:00:00.
  2. .isin(cargo_plane_ids) заменяет merge с planes (из planes нужны только id грузовых бортов).
  3. Считаем flight_cnt по first_pilot_id ДО merge с pilots:
     схлопываем таблицу до 1 строки на пилота, не раздувая память строками имён.
  4. Группировка именно по first_pilot_id защищает от склейки тёзок с одинаковым name.
  5. sort_values(["flight_cnt", "name"], ascending=[False, True]) — точный аналог
     ORDER BY COUNT(*) DESC, name ASC.
  6. .head(10)[["name"]] (двойные скобки) возвращает DataFrame с колонкой name.
"""

import pandas as pd


def solve(pilots: pd.DataFrame, flights: pd.DataFrame, planes: pd.DataFrame) -> pd.DataFrame:
    cargo_planes = planes.loc[planes["cargo_flg"] == 1, "plane_id"]

    flight_dt = pd.to_datetime(flights["flight_dt"])
    cargo_2022 = flights.loc[
        (flight_dt >= "2022-01-01")
        & (flight_dt < "2023-01-01")
        & flights["plane_id"].isin(cargo_planes)
    ]

    counts = (
        cargo_2022.groupby("first_pilot_id", as_index=False)
        .agg(flight_cnt=("flight_id", "count"))
    )

    merged = counts.merge(
        pilots[["pilot_id", "name"]],
        left_on="first_pilot_id",
        right_on="pilot_id",
        how="inner",
        validate="one_to_one",
    )

    return (
        merged.sort_values(["flight_cnt", "name"], ascending=[False, True])
        .head(10)[["name"]]
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    sample_pilots = pd.DataFrame(
        {"pilot_id": [1, 2, 3], "name": ["Смирнов", "Алексеев", "Иванов"], "age": [40, 35, 45]}
    )
    sample_planes = pd.DataFrame(
        {"plane_id": [10, 20], "cargo_flg": [1, 0], "quantity": [5, 3]}
    )
    sample_flights = pd.DataFrame(
        {
            "flight_id": [1, 2, 3, 4, 5, 6],
            "first_pilot_id": [1, 1, 2, 2, 3, 3],
            "second_pilot_id": [2, 3, 1, 3, 1, 2],
            "plane_id": [10, 10, 10, 10, 10, 20],
            "flight_dt": [
                "2022-03-01 10:00",
                "2022-12-31 23:30",  # хвост года — должен попасть!
                "2022-05-10 08:00",
                "2022-07-01 12:00",
                "2022-01-01 00:00",
                "2022-06-01 09:00",  # passenger (cargo_flg=0) — не считаем!
            ],
            "destination": ["LED", "OVB", "SVX", "KZN", "VVO", "AER"],
        }
    )
    print(solve(sample_pilots, sample_flights, sample_planes))  # Алексеев (2), Смирнов (2), Иванов (1)
