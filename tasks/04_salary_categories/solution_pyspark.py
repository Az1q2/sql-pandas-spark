"""
Задача 04: Категории зарплат (аналог LeetCode #1907).
Паттерн: 1 проход через agg(F.when) + разворот 1 строки в 3 через stack (без потери нулей).

Нюансы:
  1. Почему не unionAll из 3 filter().count(): это 3 отдельных прохода по большой таблице.
     Вариант с одним .agg(...) считает все 3 счётчика за 1 проход (3x меньше чтения с диска!).
  2. Выражение stack(3, ...) превращает 1 строку (low, mid, high) в 3 строки (category, count)
     — даже если какой-то счётчик равен 0, строка гарантированно останется.
  3. F.col("income").between(20000, 50000) включает обе границы (как в SQL).
  4. F.count(F.when(..., 1)) считает только совпадения (NULL игнорируется) и даже
     на полностью пустой таблице вернёт 0, а не NULL (в отличие от F.sum).
  5. Важно: если делать .agg(...) без groupBy, Spark сводит счётчики в 1 финальную партицию —
     для 3 чисел это безопасно и дёшево (при этом collect() на драйвер вообще не вызывается!).
"""

from pyspark.sql import DataFrame, SparkSession, functions as F


def solve(employees_income: DataFrame) -> DataFrame:
    counts = employees_income.agg(
        F.count(F.when(F.col("income") < 20000, 1)).alias("low"),
        F.count(F.when(F.col("income").between(20000, 50000), 1)).alias("mid"),
        F.count(F.when(F.col("income") > 50000, 1)).alias("high"),
    )

    return (
        counts.selectExpr(
            "stack(3, "
            "'Низкая зарплата', low, "
            "'Средняя зарплата', mid, "
            "'Высокая зарплата', high"
            ") AS (category, count)"
        )
        .orderBy(F.col("count").desc())
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-04-salary-categories").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample = spark.createDataFrame(
        [(1, 10000), (2, 15000), (3, 60000), (4, 90000)],
        schema=["id", "income"],
    )
    solve(sample).show()  # Ожидаем: Высокая (2), Низкая (2), Средняя (0)!
    spark.stop()
