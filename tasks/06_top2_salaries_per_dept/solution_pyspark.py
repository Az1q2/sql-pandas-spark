"""
Задача 06: Топ-2 уникальных зарплат в каждом отделе (аналог LeetCode #185).
Условие: вывести всех сотрудников, чья зарплата входит в топ-2 УНИКАЛЬНЫХ зарплат
         своего отдела. При ничьей на 1-м или 2-м месте выводим ВСЕХ.
Поля результата: department, employee, salary.
Сортировка: department ASC, salary DESC, employee ASC.

Паттерн: Window + F.dense_rank() + .filter() до join + .select() с alias + .orderBy().

Нюансы:
  1. Окно нельзя писать прямо внутри .filter(): Spark вернёт AnalysisException
     (как WHERE в SQL). Сначала .withColumn("rnk", F.dense_rank().over(window)),
     потом .filter(F.col("rnk") <= 2).
  2. Считаем ранг и фильтруем ДО join с departments: в join идут только строки
     топ-2, а не вся таблица employees (меньше данных на передачу).
  3. .alias("e") ставится ПОСЛЕ .withColumn() и .filter(), прямо перед join —
     иначе после трансформаций квалификатор "e" может потеряться.
     В самом window префикс "e." при этом не нужен (просто "dept_id" и "salary").
  4. Переименование после join делаем через .alias() внутри ОДНОГО .select():
     три отдельных .select() подряд отбросят колонки, а .withColumnRenamed("name", ...)
     неоднозначен, потому что колонка name есть в обеих таблицах.
  5. В отличие от PostgreSQL, в Spark F.col("salary").desc() по умолчанию ставит
     NULL в конец (NULLS LAST), однако для явности можно использовать .desc_nulls_last().
  6. Если таблица departments маленькая (справочник отделов), на больших данных
     полезно обернуть её в F.broadcast(departments), чтобы избежать Shuffle employees при join.
"""

from pyspark.sql import DataFrame, SparkSession, functions as F
from pyspark.sql.window import Window


def solve(departments: DataFrame, employees: DataFrame) -> DataFrame:
    window = Window.partitionBy('dept_id').orderBy(F.col('salary').desc())

    departments = departments.alias('d')
    employees = (
        employees
        .select('name', 'salary', 'dept_id')
        .withColumn('rnk', F.dense_rank().over(window))
        .filter(F.col('rnk') <= 2)
        .alias('e')
    )

    merged = (
        employees.join(departments, how='inner', on=(F.col('e.dept_id') == F.col('d.id')))
    )
    return (
        merged
        .select(F.col('d.name').alias('department'),
        F.col('e.name').alias('employee'),
        F.col('e.salary').alias('salary'))
        .orderBy(F.col('department').asc(), F.col('salary').desc(), F.col('employee').asc())
    )
if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-06-top2-salaries").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample_departments = spark.createDataFrame(
        [(1, "Аналитика"), (2, "Разработка")],
        schema=["id", "name"],
    )
    sample_employees = spark.createDataFrame(
        [
            (1, "Анна", 200000, 1),
            (2, "Иван", 200000, 1),
            (3, "Ольга", 150000, 1),
            (4, "Пётр", 120000, 1),
            (5, "Мария", 250000, 2),
            (6, "Сергей", 180000, 2),
            (7, "Дмитрий", 180000, 2),
        ],
        schema=["id", "name", "salary", "dept_id"],
    )
    solve(sample_departments, sample_employees).show()
    # Ожидаем:
    #   Аналитика  | Анна    | 200000
    #   Аналитика  | Иван    | 200000
    #   Аналитика  | Ольга   | 150000
    #   Разработка | Мария   | 250000
    #   Разработка | Дмитрий | 180000
    #   Разработка | Сергей  | 180000
    spark.stop()
