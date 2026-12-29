"""
Задача 11: Вторая по величине уникальная зарплата (аналог LeetCode #176).
Условие: вывести ВТОРУЮ по величине УНИКАЛЬНУЮ зарплату в таблице employees.
         Если её нет — вернуть ОДНУ строку со значением NULL (не пустой DataFrame!).
Поля результата: second_highest_salary.

Паттерн: Window + F.dense_rank() + .desc_nulls_last() + filter(rnk == 2) + agg(F.max()).

Нюансы:
  1. .agg(F.max("salary")) БЕЗ groupBy на пустом DataFrame (когда rnk == 2 не нашёл строк)
     гарантированно возвращает ровно 1 строку со значением null (как MAX() в SQL).
  2. .desc_nulls_last() явно отправляет null в конец (в Spark desc() тоже ставит null в конец
     по умолчанию, но явный вызов читается однозначно).
  3. F.dense_rank() считает именно уникальные значения зарплат без пропусков.
"""

from pyspark.sql import DataFrame, SparkSession, functions as F
from pyspark.sql.window import Window


def solve(employees: DataFrame) -> DataFrame:
    window = Window.orderBy(F.col("salary").desc_nulls_last())

    return (
        employees.select("salary")
        .withColumn("rnk", F.dense_rank().over(window))
        .filter(F.col("rnk") == 2)
        .agg(F.max("salary").alias("second_highest_salary"))
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-11-second-highest").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample_1 = spark.createDataFrame([(1, 200000), (2, 200000), (3, 150000), (4, 100000)], ["id", "salary"])
    sample_2 = spark.createDataFrame([(1, 200000), (2, 200000)], ["id", "salary"])
    solve(sample_1).show()  # 150000
    solve(sample_2).show()  # null (1 строка!)
    spark.stop()
