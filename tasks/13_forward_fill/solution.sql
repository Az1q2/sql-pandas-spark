-- Задача 13: Поиск последних известных значений (Forward Fill / ffill)
-- Условие: заполнить все NULL в поле value ПОСЛЕДНИМ известным (непустым) значением
--          для этого же товара (sku) до текущей даты включительно.
--          Если предыдущих непустых значений ещё не было — оставить NULL.
-- Поля результата: sku, dt, filled_value.
-- Сортировка: sku ASC, dt ASC.
-- Схема: products(sku, dt, value) — (sku, dt) уникальны; dt: INT, value: INT (может быть NULL).
--
-- Паттерн: Forward Fill (ffill) — накопительный COUNT(value) как ID группы
--          + MAX(value) OVER (PARTITION BY sku, grp).
--
-- Нюансы:
--   1. В классическом PostgreSQL нет LAST_VALUE(value) IGNORE NULLS, поэтому используем трюк из 2 шагов:
--      COUNT(value) пропускает NULL, значит каждое новое число увеличивает ct_val на +1,
--      а идущие следом NULL остаются в той же группе (начальные NULL попадают в группу 0 -> MAX = NULL).
--   2. Второе окно ОБЯЗАТЕЛЬНО партиционировать по (sku, ct_val):
--      без sku товары 101 и 102 с одинаковым ct_val = 1 склеятся, и sku=102 получит значение 100 от sku=101!
--   3. Во втором окне ORDER BY c.dt лишний: в каждой группе (sku, ct_val) ровно одно непустое значение,
--      поэтому MAX(c.value) OVER (PARTITION BY c.sku, c.ct_val) проще и нагляднее.
--   4. Если на входе дата может называться "date", в PostgreSQL это non-reserved слово (работает),
--      но в переносимом SQL безопаснее называть колонку dt / event_date.
--
-- Входная таблица products:
--   sku | dt | value
--   ----+----+------
--   101 | 1  | NULL   -- предыдущих нет -> остаётся NULL
--   101 | 2  | 100
--   101 | 3  | NULL   -- протягивается 100
--   101 | 4  | NULL   -- протягивается 100
--   101 | 5  | 120
--   101 | 6  | NULL   -- протягивается 120
--   ----+----+------
--   102 | 1  | 50     -- другой товар (не берёт 120 от sku=101!)
--   102 | 2  | NULL   -- протягивается 50
--   102 | 3  | 75
--
-- Ожидаемый результат:
--   sku | dt | filled_value
--   ----+----+-------------
--   101 | 1  | NULL
--   101 | 2  | 100
--   101 | 3  | 100
--   101 | 4  | 100
--   101 | 5  | 120
--   101 | 6  | 120
--   102 | 1  | 50
--   102 | 2  | 50
--   102 | 3  | 75

WITH ct AS (
    SELECT
        p.sku sku,
        p.dt dt,
        p.value value,
        COUNT(value) OVER (PARTITION BY p.sku ORDER BY dt) ct_val
    FROM products p
)
SELECT
    c.sku sku,
    c.dt dt,
    MAX(c.value) OVER (PARTITION BY c.ct_val, c.sku) filled_value
FROM ct c
ORDER BY c.sku ASC, c.dt ASC