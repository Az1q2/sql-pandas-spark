"""
Задача 13: Поиск последних известных значений (Forward Fill / ffill).
Условие: заполнить все NULL/NaN в поле value последним известным значением
         для данного sku до текущего dt включительно (в начале оставить NULL/NaN).
Поля результата: sku, dt, filled_value.
Сортировка: sku ASC, dt ASC.

Паттерн: sort_values(["sku", "dt"]) + .groupby("sku")["value"].ffill().

Нюансы:
  1. В Pandas Forward Fill делается одним встроенным методом .ffill() (без трюка с COUNT).
  2. Обязательна сортировка по ["sku", "dt"] ДО .ffill(): метод тянет значение строго сверху вниз.
  3. groupby("sku") гарантирует, что значение 120 от sku=101 не перетечёт в sku=102,
     а начальный NaN у sku=101 останется NaN.
"""

import pandas as pd


def solve(products: pd.DataFrame) -> pd.DataFrame:
    df = products[["sku", "dt", "value"]].sort_values(["sku", "dt"]).reset_index(drop=True)
    df["filled_value"] = df.groupby("sku")["value"].ffill()
    return df[["sku", "dt", "filled_value"]]


if __name__ == "__main__":
    sample_products = pd.DataFrame(
        {
            "sku": [101, 101, 101, 101, 101, 101, 102, 102, 102],
            "dt": [1, 2, 3, 4, 5, 6, 1, 2, 3],
            "value": [None, 100, None, None, 120, None, 50, None, 75],
        }
    )
    print(solve(sample_products))
    # Ожидаем filled_value: [NaN, 100, 100, 100, 120, 120, 50, 50, 75]
