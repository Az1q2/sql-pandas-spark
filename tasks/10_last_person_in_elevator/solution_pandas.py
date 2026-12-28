"""
Задача 10: Последний человек в лифте (накопительный итог с порогом, аналог LeetCode #1204).
Условие: люди заходят в лифт строго по очереди (turn: 1, 2, 3, ...).
         Лифт выдерживает не более 1000 кг ВКЛЮЧИТЕЛЬНО (<= 1000).
         Вывести имя (person_name) ПОСЛЕДНЕГО человека, который сможет войти,
         не превысив лимит 1000 кг.
Поля результата: person_name.

Паттерн: sort_values("turn") + .cumsum() + фильтр <= 1000 + .tail(1)[["person_name"]].

Нюансы:
  1. Обязательна сортировка по "turn" ДО .cumsum(): в тестовых данных строки перемешаны,
     а .cumsum() идёт строго по порядку строк.
  2. Условие <= 1000 оставляет всех, кто помещается (включая ровно 1000 кг у Виктора).
  3. Поскольку датафрейм уже отсортирован по turn по возрастанию, .tail(1) забирает
     последнего поместившегося (аналог ORDER BY turn DESC LIMIT 1).
  4. Двойные скобки [["person_name"]] возвращают DataFrame, а не Series.
"""

import pandas as pd


def solve(queue: pd.DataFrame) -> pd.DataFrame:
    df = queue[["person_name", "weight", "turn"]].sort_values("turn").copy()
    df["total_weight"] = df["weight"].cumsum()

    return (
        df.loc[df["total_weight"] <= 1000, ["person_name"]]
        .tail(1)
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    sample_queue = pd.DataFrame(
        {
            "person_id": [5, 1, 3, 2, 4],
            "person_name": ["Виктор", "Алиса", "Дмитрий", "Борис", "Галина"],
            "weight": [350, 250, 200, 400, 150],
            "turn": [3, 1, 5, 2, 4],
        }
    )
    print(solve(sample_queue))
    # Ожидаем:
    #   person_name
    #   Виктор
