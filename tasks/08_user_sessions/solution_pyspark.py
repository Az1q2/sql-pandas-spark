"""
Задача 08: Сессии пользователя (сессионизация событий).
Условие: пронумеровать сессии для КАЖДОГО пользователя (user_id), начиная с 1.
         Событие начинает НОВУЮ сессию, если оно первое у пользователя или
         если с ПРЕДЫДУЩЕГО события этого же пользователя прошло СТРОГО БОЛЬШЕ 30 минут.
         Если прошло ровно 30 минут — это всё ещё ТА ЖЕ сессия.
Поля результата: event_id, user_id, event_ts, session_num.
Сортировка: user_id ASC, event_ts ASC, event_id ASC.

Паттерн: Window + F.lag() + флаг 1/0 через F.when() + накопительная F.sum().over(...).

Нюансы:
  1. Разница timestamp в секундах: F.col("event_ts").cast("long") - prev_ts.cast("long")
     даёт точное число секунд (30 минут = 1800 секунд) без возни с форматом строк.
  2. Раздельные ветки F.when(prev_ts.isNull(), 1).when(gap_seconds > 1800, 1).otherwise(0):
     явно обрабатывают первое событие пользователя (чтобы сессии шли с 1, а не с 0)
     и не зависят от трёхзначной логики OR с NULL.
  3. Строгое '>' (1800 не больше 1800): пауза ровно 30 минут остаётся в той же сессии.
  4. rowsBetween(unboundedPreceding, currentRow) в накопительной сумме гарантирует
     строго построчное накопление (даже если две записи совпадут по времени).
  5. Вторичный ключ event_id в orderBy делает порядок детерминированным.
"""

from pyspark.sql import DataFrame, SparkSession, functions as F
from pyspark.sql.window import Window


def solve(events: DataFrame) -> DataFrame:
    window = Window.partitionBy("user_id").orderBy("event_ts", "event_id")

    prev_ts = F.lag("event_ts").over(window)
    gap_seconds = F.col("event_ts").cast("long") - prev_ts.cast("long")
    is_new = (
        F.when(prev_ts.isNull(), 1)
        .when(gap_seconds > 30 * 60, 1)
        .otherwise(0)
    )

    return (
        events.select("event_id", "user_id", "event_ts")
        .withColumn("is_new", is_new)
        .withColumn(
            "session_num",
            F.sum("is_new").over(
                window.rowsBetween(Window.unboundedPreceding, Window.currentRow)
            ),
        )
        .select("event_id", "user_id", "event_ts", "session_num")
        .orderBy(F.col("user_id").asc(), F.col("event_ts").asc(), F.col("event_id").asc())
    )


if __name__ == "__main__":
    spark = SparkSession.builder.appName("task-08-user-sessions").master("local[*]").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    sample_events = spark.createDataFrame(
        [
            (1, 1, "2026-12-01 10:00:00"),
            (2, 1, "2026-12-01 10:20:00"),
            (3, 1, "2026-12-01 10:50:00"),
            (4, 1, "2026-12-01 11:25:00"),
            (5, 1, "2026-12-01 11:40:00"),
            (6, 2, "2026-12-01 12:00:00"),
            (7, 2, "2026-12-01 14:00:00"),
            (8, 2, "2026-12-01 15:00:00"),
        ],
        schema=["event_id", "user_id", "event_ts"],
    ).withColumn("event_ts", F.to_timestamp("event_ts"))

    solve(sample_events).show()
    # Ожидаем session_num: 1, 1, 1, 2, 2, 1, 2, 3
    spark.stop()
