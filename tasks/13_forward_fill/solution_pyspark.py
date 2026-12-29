"""
Задача 13: Поиск последних известных значений (Forward Fill / ffill).
Условие: заполнить все NULL в поле value последним известным значением
         для данного sku до текущего dt включительно (в начале оставить NULL).
Поля результата: sku, dt, filled_value.
Сортировка: sku ASC, dt ASC.

Паттерн: Window + F.last("value", ignorenulls=True).over(...).

Нюансы:
  1. В PySpark, в отличие от классического PostgreSQL, есть встроенный параметр ignorenulls=True
     у F.last() — двухшаговый трюк с COUNT не нужен.
  2. rowsBetween(Window.unboundedPreceding, Window.currentRow) смотрит строго назад до текущей строки;
     начальный null у sku=101 остаётся null.
  3. partitionBy("sku") изолирует товары друг от друга.
"""

from pyspark.sql import DataFrame, SparkSession, functions as F
from pyspark.sql.window import Window


def solve(products: DataFrame) -> DataFrame:
    window = (
        Window.partitionBy("sku")
        .orderBy("dt")
        .rowsBetween(Window.unboundedPreceding, Window.currentRow)
    )

    return (
        products.select("sku", "dt", "value")
        .withColumn("filled_value", F.last("value", ignorenulls=True).over(window))
        .select("sku", "dt", "filled_value")
        .orderBy(F.col("sku").asc(), F.col("dt").asc())
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-13-forward-fill").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample_products = spark.createDataFrame(
        [
            (101, 1, None), (101, 2, 100), (101, 3, None),
            (101, 4, None), (101, 5, 120), (101, 6, None),
            (102, 1, 50), (102, 2, None), (102, 3, 75),
        ],
        schema=["sku", "dt", "value"],
    )

    solve(sample_products).show()
    # Ожидаем filled_value: null, 100, 100, 100, 120, 120, 50, 50, 75
    spark.stop()
