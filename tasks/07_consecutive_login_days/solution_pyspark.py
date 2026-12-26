"""
Задача 07: Клиенты, заходившие 3 и более дней подряд (Gaps & Islands).
Условие: вывести идентификаторы пользователей (user_id), у которых есть хотя бы одна
         серия из 3 или более КАЛЕНДАРНЫХ дней подряд с входом в приложение.
         Один пользователь может заходить несколько раз в день и иметь несколько таких серий —
         в результате каждый user_id должен встретиться один раз.
Поля результата: user_id.
Сортировка: user_id ASC.

Паттерн: Gaps & Islands — dropDuplicates + F.row_number() + F.date_sub() + groupBy/agg + filter.

Нюансы:
  1. .dropDuplicates(["user_id", "login_date"]) ДО окна: повторные входы в один день
     (как у user_id=3 с тремя входами 01.12) иначе сдвинут rn и засчитаются за серию.
  2. F.row_number() в Spark возвращает IntegerType (int), а F.date_sub в Spark 3.x принимает
     колонку с днями напрямую — дополнительный cast (как ::int в PostgreSQL) не нужен.
  3. Если на входе TIMESTAMP вместо DATE, сначала приводим F.to_date("login_date"),
     иначе время сломает и dropDuplicates, и разницу календарных дней.
  4. .select("user_id").distinct() после filter: у user_id=4 две длинные серии (01-04 и 06-08),
     без distinct он попадёт в результат дважды.
  5. F.date_sub(..., F.col("rn")) работает для любой длины серии (3, 7, 30 дней подряд);
     для фиксированного N = 3 альтернатива — F.datediff(col, F.lag(col, 2).over(w)) == 2.
"""

from pyspark.sql import DataFrame, SparkSession, functions as F
from pyspark.sql.window import Window


def solve(logins: DataFrame) -> DataFrame:
    window = Window.partitionBy("user_id").orderBy("login_date")

    return (
        logins.select("user_id", "login_date")
        .dropDuplicates(["user_id", "login_date"])
        .withColumn("rn", F.row_number().over(window))
        .withColumn("grp", F.date_sub(F.col("login_date"), F.col("rn")))
        .groupBy("user_id", "grp")
        .agg(F.count("*").alias("streak_len"))
        .filter(F.col("streak_len") >= 3)
        .select("user_id")
        .distinct()
        .orderBy(F.col("user_id").asc())
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-07-consecutive-days").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample_logins = spark.createDataFrame(
        [
            (1, "2026-12-01"), (1, "2026-12-02"), (1, "2026-12-02"), (1, "2026-12-03"),
            (2, "2026-12-01"), (2, "2026-12-02"), (2, "2026-12-04"), (2, "2026-12-05"),
            (3, "2026-12-01"), (3, "2026-12-01"), (3, "2026-12-01"),
            (4, "2026-12-01"), (4, "2026-12-02"), (4, "2026-12-03"), (4, "2026-12-04"),
            (4, "2026-12-06"), (4, "2026-12-07"), (4, "2026-12-08"),
            (5, "2026-12-10"), (5, "2026-12-12"), (5, "2026-12-13"),
        ],
        schema=["user_id", "login_date"],
    ).withColumn("login_date", F.to_date("login_date"))

    solve(sample_logins).show()
    # Ожидаем:
    #   user_id
    #   1
    #   4
    spark.stop()
