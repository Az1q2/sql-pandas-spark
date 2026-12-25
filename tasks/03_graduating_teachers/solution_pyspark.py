"""
Задача 03: Преподаватели выпускных классов (аналог LeetCode #1045).
Паттерн: Broadcast left_semi фильтр + groupBy + count_distinct == total.

Нюансы:
  1. F.broadcast(classes_11) + how="left_semi": фильтрует большую таблицу schedule
     по маленькому справочнику 11-х классов БЕЗ Shuffle schedule и без лишних колонок справа.
     (Если бы class был огромным, F.broadcast нужно убрать.)
  2. F.count_distinct("class"), а не F.count("*"): считаем уникальные 11-е классы,
     а не количество уроков (4 урока в одном 11А -> 1, а не 4).
  3. total_c11 = classes_11.count() — безопасный Action (возвращает 1 int, не collect()).
     Если 11-х классов 0, возвращаем пустой DataFrame без сканирования schedule.
  4. F.col("name").startswith("11") — точный аналог SQL LIKE '11%'.
  5. При переименовании id -> class в classes_11 удобно писать on="class" вместо выражения.
"""

from pyspark.sql import DataFrame, SparkSession, functions as F


def solve(classes: DataFrame, schedule: DataFrame) -> DataFrame:
    classes_11 = (
        classes.filter(F.col("name").startswith("11"))
        .select(F.col("id").alias("class"))
        .distinct()
    )
    total_c11 = classes_11.count()
    if total_c11 == 0:
        return schedule.limit(0).select("teacher")

    return (
        schedule.join(F.broadcast(classes_11), on="class", how="left_semi")
        .groupBy("teacher")
        .agg(F.count_distinct("class").alias("c11_cnt"))
        .filter(F.col("c11_cnt") == total_c11)
        .select("teacher")
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-03-graduating-teachers").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample_classes = spark.createDataFrame(
        [(1, "11А"), (2, "11Б"), (3, "11В"), (4, "10А")],
        schema=["id", "name"],
    )
    sample_schedule = spark.createDataFrame(
        [(2, 1), (2, 2), (2, 3), (2, 1), (5, 1), (5, 1), (5, 1), (7, 1), (7, 2), (7, 3), (7, 4)],
        schema=["teacher", "class"],
    )
    solve(sample_classes, sample_schedule).show()  # Ожидаем: 2, 7
    spark.stop()
