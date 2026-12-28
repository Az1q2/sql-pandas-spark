"""
Задача 09: Retention Day-1 по когортам регистрации.
Условие: для каждой даты регистрации (reg_date) посчитать cohort_size,
         retained_d1 (вернулись ровно на reg_date + 1) и retention_d1_pct (округление до 2 знаков).
Поля результата: reg_date, cohort_size, retained_d1, retention_d1_pct.
Сортировка: reg_date ASC.

Паттерн: дедупликация activity до join + LEFT join с F.date_add(reg_date, 1) в on + groupBy/agg.

Нюансы:
  1. Убираем дубли (user_id, activity_date) ДО join: это уменьшает размер Shuffle
     и исключает раздувание строк справа (два входа в D+1 не превратятся в 2 строки).
  2. Переименовываем user_id в act_user_id справа — после join не будет двусмысленных
     колонок с одинаковым именем user_id.
  3. Условие a.activity_date == F.date_add(r.reg_date, 1) ставится именно в `on` у left join
     (как в SQL), иначе невернувшиеся пользователи выпадут из cohort_size.
  4. F.count("act_user_id") игнорирует NULL у невернувшихся (если дубли убраны до join),
     а для полной страховки можно использовать F.countDistinct("act_user_id").
"""

from pyspark.sql import DataFrame, SparkSession, functions as F


def solve(registrations: DataFrame, activity: DataFrame) -> DataFrame:
    regs = registrations.select("user_id", "reg_date")
    act = (
        activity.select("user_id", "activity_date")
        .dropDuplicates(["user_id", "activity_date"])
        .withColumnRenamed("user_id", "act_user_id")
    )

    joined = regs.join(
        act,
        on=(
            (regs["user_id"] == act["act_user_id"])
            & (act["activity_date"] == F.date_add(regs["reg_date"], 1))
        ),
        how="left",
    )

    return (
        joined.groupBy("reg_date")
        .agg(
            F.countDistinct("user_id").alias("cohort_size"),
            F.countDistinct("act_user_id").alias("retained_d1"),
        )
        .withColumn(
            "retention_d1_pct",
            F.round(100.0 * F.col("retained_d1") / F.col("cohort_size"), 2),
        )
        .orderBy(F.col("reg_date").asc())
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-09-retention-d1").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample_registrations = spark.createDataFrame(
        [
            (1, "2026-12-01"), (2, "2026-12-01"), (3, "2026-12-01"),
            (4, "2026-12-02"), (5, "2026-12-02"),
        ],
        schema=["user_id", "reg_date"],
    ).withColumn("reg_date", F.to_date("reg_date"))

    sample_activity = spark.createDataFrame(
        [
            (1, "2026-12-01"), (1, "2026-12-02"), (1, "2026-12-02"),
            (2, "2026-12-01"), (2, "2026-12-03"),
            (4, "2026-12-02"), (4, "2026-12-03"),
            (5, "2026-12-02"),
        ],
        schema=["user_id", "activity_date"],
    ).withColumn("activity_date", F.to_date("activity_date"))

    solve(sample_registrations, sample_activity).show()
    # Ожидаем:
    #   2026-12-01 | 3 | 1 | 33.33
    #   2026-12-02 | 2 | 1 | 50.00
    spark.stop()
