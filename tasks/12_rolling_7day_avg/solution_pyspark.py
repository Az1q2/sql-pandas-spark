"""
Задача 12: Скользящее среднее выручки за 7 дней (Rolling Average).
Условие: для каждого дня (dt) посчитать среднюю выручку (avg_7d) за окно
         из текущего дня и 6 предыдущих дней (до 7 строк), округлённую до 2 знаков.
Поля результата: dt, revenue, avg_7d.
Сортировка: dt ASC.

Паттерн: Window.orderBy("dt").rowsBetween(-6, Window.currentRow) + F.round(F.avg().over(), 2).

Нюансы:
  1. rowsBetween(-6, Window.currentRow) — 6 предыдущих строк + текущая = 7 строк.
  2. На первых 6 строках Spark сам усредняет только по существующим строкам (без null).
  3. Если возможны пропуски календарных дат, используют rangeBetween(-6 * 86400, 0)
     по unix_timestamp (или достраивают календарь через sequence + explode).
"""

from pyspark.sql import DataFrame, SparkSession, functions as F
from pyspark.sql.window import Window


def solve(daily_revenue: DataFrame) -> DataFrame:
    window = Window.orderBy("dt").rowsBetween(-6, Window.currentRow)

    return (
        daily_revenue.select("dt", "revenue")
        .withColumn("avg_7d", F.round(F.avg("revenue").over(window), 2))
        .orderBy(F.col("dt").asc())
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-12-rolling-7d").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample_revenue = spark.createDataFrame(
        [
            ("2026-12-01", 10), ("2026-12-02", 20), ("2026-12-03", 30), ("2026-12-04", 40),
            ("2026-12-05", 50), ("2026-12-06", 60), ("2026-12-07", 70), ("2026-12-08", 80),
        ],
        schema=["dt", "revenue"],
    ).withColumn("dt", F.to_date("dt"))

    solve(sample_revenue).show()
    # Ожидаем avg_7d: 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 50.0
    spark.stop()
