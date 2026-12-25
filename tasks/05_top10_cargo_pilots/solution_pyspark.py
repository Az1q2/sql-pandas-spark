"""
Задача 05: ТОП-10 капитанов грузовых авиаперевозок.
Паттерн: фильтрация до join + broadcast left_semi + groupBy до join с пилотами + orderBy + limit.

Нюансы:
  1. Полуоткрытый интервал [2022-01-01, 2023-01-01) вместо F.year(flight_dt) == 2022:
     позволяет использовать predicate pushdown / партиционирование по дате (на Parquet/Iceberg)
     и не теряет 31 декабря после 00:00:00.
  2. planes обычно маленький справочник -> F.broadcast(cargo_planes) + how="left_semi":
     фильтруем большую таблицу flights БЕЗ Shuffle flights и без лишних колонок справа.
  3. Считаем flight_cnt по first_pilot_id ДО join с pilots — в groupBy/Shuffle не тащим строки name.
     (Группировка по first_pilot_id также не склеивает тёзок!)
  4. На уже свёрнутых строках джойним pilots[["pilot_id", "name"]] и делаем orderBy + limit(10).
  5. orderBy(...).limit(10) вместо Window + row_number: нужен один общий топ-10 с чёткой
     вторичной сортировкой, оконная функция тут лишняя.
"""

from pyspark.sql import DataFrame, SparkSession, functions as F


def solve(pilots: DataFrame, flights: DataFrame, planes: DataFrame) -> DataFrame:
    cargo_planes = (
        planes.filter(F.col("cargo_flg") == 1)
        .select("plane_id")
        .distinct()
    )

    counts = (
        flights.filter(
            (F.col("flight_dt") >= "2022-01-01")
            & (F.col("flight_dt") < "2023-01-01")
        )
        .join(F.broadcast(cargo_planes), on="plane_id", how="left_semi")
        .groupBy("first_pilot_id")
        .agg(F.count("*").alias("flight_cnt"))
    )

    return (
        counts.join(
            pilots.select("pilot_id", "name"),
            on=F.col("first_pilot_id") == F.col("pilot_id"),
            how="inner",
        )
        .orderBy(F.col("flight_cnt").desc(), F.col("name").asc())
        .limit(10)
        .select("name")
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-05-top10-pilots").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample_pilots = spark.createDataFrame(
        [(1, "Смирнов", 40), (2, "Алексеев", 35), (3, "Иванов", 45)],
        schema=["pilot_id", "name", "age"],
    )
    sample_planes = spark.createDataFrame(
        [(10, 1, 5), (20, 0, 3)],
        schema=["plane_id", "cargo_flg", "quantity"],
    )
    sample_flights = spark.createDataFrame(
        [
            (1, 1, 2, 10, "2022-03-01 10:00:00", "LED"),
            (2, 1, 3, 10, "2022-12-31 23:30:00", "OVB"),
            (3, 2, 1, 10, "2022-05-10 08:00:00", "SVX"),
            (4, 2, 3, 10, "2022-07-01 12:00:00", "KZN"),
            (5, 3, 1, 10, "2022-01-01 00:00:00", "VVO"),
            (6, 3, 2, 20, "2022-06-01 09:00:00", "AER"),
        ],
        schema=["flight_id", "first_pilot_id", "second_pilot_id", "plane_id", "flight_dt", "destination"],
    )
    solve(sample_pilots, sample_flights, sample_planes).show()
    spark.stop()
