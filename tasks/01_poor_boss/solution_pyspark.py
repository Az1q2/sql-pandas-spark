"""
Задача 01: Бедный начальник (аналог LeetCode #181).
Паттерн: Self Join на 1 уровень (прямой начальник: e.chief_id == m.id).

Нюансы:
  1. Алиасы .alias("e") и .alias("m") обязательны — без них Spark упадёт с Ambiguous reference
     на колонках id и salary.
  2. Справа сразу делаем select("id", "salary") — меньше данных поедет в Shuffle.
  3. left_semi тут НЕ подходит: нам нужна колонка m.salary для сравнения, а left_semi её не отдаёт.
  4. Директор (chief_id = NULL) отсечётся сам: в Spark '=' не склеивает NULL == NULL.
  5. Условие e.salary > m.salary в INNER JOIN оптимизатор Catalyst выполнит одинаково,
     стоит ли оно внутри on=(...) или в .filter(...).
  6. В self-join большой таблицы оба входа обычно одного размера -> SortMergeJoin (Shuffle обоих),
     а не BroadcastHashJoin.
"""

from pyspark.sql import DataFrame, SparkSession, functions as F


def solve(employees: DataFrame) -> DataFrame:
    emp = employees.alias("e")
    mgr = employees.select("id", "salary").alias("m")

    return (
        emp.join(mgr, on=F.col("e.chief_id") == F.col("m.id"), how="inner")
        .filter(F.col("e.salary") > F.col("m.salary"))
        .select(F.col("e.name").alias("name"))
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-01-poor-boss").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample = spark.createDataFrame(
        [
            (1, 1, None, "Boss", 100),
            (2, 1, 1, "Anna", 120),
            (3, 2, 1, "Ivan", 90),
            (4, 1, 2, "Olga", 130),
        ],
        schema=["id", "department_id", "chief_id", "name", "salary"],
    )
    solve(sample).show()  # Ожидаем: Anna, Olga
    spark.stop()
