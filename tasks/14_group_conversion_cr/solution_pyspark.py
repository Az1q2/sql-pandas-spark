"""
Задача 14: Конверсия пользователя vs конверсия его группы (A/B-метрики).
Условие: посчитать user_cr (NULL при sessions = 0), group_cr (сумма/сумма, не среднее долей!)
         и флаг is_above_group_cr (user_cr > group_cr, либо NULL при sessions = 0).
Поля результата: user_id, ab_group, user_cr, group_cr, is_above_group_cr.
Сортировка: user_id ASC.

Паттерн: Window.partitionBy("ab_group") + 2 оконные F.sum() + F.when()/F.nullif() + сравнение до F.round().

Нюансы:
  1. Групповой CR считается как отношение оконных сумм, а не F.avg(user_cr).
  2. F.when(denom != 0, num / denom) возвращает null при нулевом знаменателе
     (в PySpark 3.5 также работает ANSI-безопасное деление F.try_divide / F.nullif).
  3. Сравнение raw_user_cr > raw_group_cr выполняется ДО F.round(..., 4),
     и при raw_user_cr = null автоматически возвращает null.
"""

from pyspark.sql import DataFrame, SparkSession, functions as F
from pyspark.sql.window import Window


def solve(ab_log: DataFrame) -> DataFrame:
    window = Window.partitionBy("ab_group")

    group_conv = F.sum("conversions").over(window)
    group_sess = F.sum("sessions").over(window)

    raw_user_cr = F.when(F.col("sessions") != 0, F.col("conversions") / F.col("sessions"))
    raw_group_cr = F.when(group_sess != 0, group_conv / group_sess)

    return (
        ab_log.select("user_id", "ab_group", "sessions", "conversions")
        .withColumn("raw_user_cr", raw_user_cr)
        .withColumn("raw_group_cr", raw_group_cr)
        .select(
            "user_id",
            "ab_group",
            F.round("raw_user_cr", 4).alias("user_cr"),
            F.round("raw_group_cr", 4).alias("group_cr"),
            (F.col("raw_user_cr") > F.col("raw_group_cr")).alias("is_above_group_cr"),
        )
        .orderBy(F.col("user_id").asc())
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-14-group-cr").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample_log = spark.createDataFrame(
        [
            (1, "A", 100, 10),
            (2, "A", 0, 0),
            (3, "A", 1, 1),
            (4, "B", 50, 10),
            (5, "B", 50, 5),
        ],
        schema=["user_id", "ab_group", "sessions", "conversions"],
    )

    solve(sample_log).show()
    # Ожидаем group_cr: 0.1089, 0.1089, 0.1089, 0.15, 0.15
    # Ожидаем is_above_group_cr: false, null, true, true, false
    spark.stop()
