"""
Задача 02: Зарплатный диапазон по отделам.
Паттерн: Narrow-фильтр до Wide-операции (groupBy) + агрегаты MIN/MAX за 1 проход.

Нюансы:
  1. join с units не нужен — units.name не требуется, а лишний join дал бы ненужный Shuffle.
     (Если нужно проверить наличие unit_id в маленьком справочнике units:
      employees.join(F.broadcast(units.select(F.col("id").alias("unit_id"))), "unit_id", "left_semi").)
  2. .filter(F.col("fired") == 0) ставим ДО groupBy — меньше строк поедет в Shuffle по unit_id.
  3. F.min и F.max внутри одного .agg(...) считаются за 1 проход по данным.
  4. Строки с fired IS NULL отсекаются условием fired == 0; NULL в salary игнорируются в MIN/MAX.
  5. Простой синтаксис: F.min("salary") и F.min(F.col("salary")) равнозначны, пока нет выражения.
"""

from pyspark.sql import DataFrame, SparkSession, functions as F


def solve(employees: DataFrame) -> DataFrame:
    return (
        employees.filter(F.col("fired") == 0)
        .groupBy("unit_id")
        .agg(
            F.min("salary").alias("min_salary"),
            F.max("salary").alias("max_salary"),
        )
        .orderBy("unit_id")
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-02-salary-range").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample = spark.createDataFrame(
        [
            (1, 2, 80000, 0),
            (2, 1, 180000, 0),
            (3, 1, 310000, 0),
            (4, 2, 10000, 1),
            (5, 3, 95000, 0),
        ],
        schema=["id", "unit_id", "salary", "fired"],
    )
    solve(sample).show()
    spark.stop()
