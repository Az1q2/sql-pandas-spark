"""
Задача 10: Последний человек в лифте (накопительный итог с порогом, аналог LeetCode #1204).
Условие: люди заходят в лифт строго по очереди (turn: 1, 2, 3, ...).
         Лифт выдерживает не более 1000 кг ВКЛЮЧИТЕЛЬНО (<= 1000).
         Вывести имя (person_name) ПОСЛЕДНЕГО человека, который сможет войти,
         не превысив лимит 1000 кг.
Поля результата: person_name.

Паттерн: Window.orderBy("turn").rowsBetween(...) + F.sum().over() + filter(<= 1000) + orderBy desc + limit(1).

Нюансы:
  1. Window без partitionBy считает накопительный итог по всей очереди целиком.
     (На большом кластере это сводит данные в одну партицию — для мелких очередей ок.)
  2. rowsBetween(Window.unboundedPreceding, Window.currentRow) явно фиксирует
     построчное накопление от начала очереди до текущего человека.
  3. Условие <= 1000 включает Виктора с суммарным весом ровно 1000 кг.
  4. orderBy(F.col("turn").desc()).limit(1) возвращает последнего вошедшего.
"""

from pyspark.sql import DataFrame, SparkSession, functions as F
from pyspark.sql.window import Window


def solve(queue: DataFrame) -> DataFrame:
    window = (
        Window.orderBy("turn")
        .rowsBetween(Window.unboundedPreceding, Window.currentRow)
    )

    return (
        queue.select("person_name", "weight", "turn")
        .withColumn("total_weight", F.sum("weight").over(window))
        .filter(F.col("total_weight") <= 1000)
        .orderBy(F.col("turn").desc())
        .limit(1)
        .select("person_name")
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-10-last-person").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample_queue = spark.createDataFrame(
        [
            (5, "Виктор", 350, 3),
            (1, "Алиса", 250, 1),
            (3, "Дмитрий", 200, 5),
            (2, "Борис", 400, 2),
            (4, "Галина", 150, 4),
        ],
        schema=["person_id", "person_name", "weight", "turn"],
    )

    solve(sample_queue).show()
    # Ожидаем:
    #   person_name
    #   Виктор
    spark.stop()
