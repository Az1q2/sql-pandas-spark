-- Задача 10: Последний человек в лифте (накопительный итог с порогом, аналог LeetCode #1204)
-- Условие: люди заходят в лифт строго по очереди (колонка turn: 1, 2, 3, ...).
--          Лифт выдерживает не более 1000 кг ВКЛЮЧИТЕЛЬНО (<= 1000).
--          Вывести имя (person_name) ПОСЛЕДНЕГО человека, который сможет войти,
--          не превысив лимит 1000 кг.
--          (В таблице строки могут быть перемешаны — порядок определяется именно turn!)
-- Поля результата: person_name.
-- Схема: queue(person_id, person_name, weight, turn).
--
-- Паттерн: Running Total (накопительный итог) + фильтр по порогу + ORDER BY ... DESC LIMIT 1.
--
-- Нюансы:
--   1. Оконная сумма SUM(weight) OVER (ORDER BY turn ASC) работает за один проход (O(N log N)),
--      в отличие от Self Join (q1.turn >= q2.turn), который квадратично раздувается (O(N^2)).
--   2. Граничное значение 1000: условие "не более 1000 включительно" —
--      Виктор (накопительный вес ровно 1000) НЕ превышает лимит (> 1000 даёт FALSE -> 0) и проходит.
--   3. ORDER BY turn (не person_id!): в таблице строки перемешаны, а порядок входа задаётся turn.
--   4. Если возможны одинаковые значения в ORDER BY, явно добавляют
--      ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW.
--   5. Альтернатива без CASE: сохранить саму сумму AS total_weight и фильтровать WHERE total_weight <= 1000.
--      Ненужные в ответе person_id и weight из CTE можно убрать.
--
-- Входная таблица queue:
--   person_id | person_name | weight | turn
--   ----------+-------------+--------+-----
--   5         | Виктор      | 350    | 3     -- накопленный вес: 250 + 400 + 350 = 1000 (<= 1000, ОК!)
--   1         | Алиса       | 250    | 1     -- накопленный вес: 250
--   3         | Дмитрий     | 200    | 5     -- накопленный вес: 1350 (> 1000, перегруз)
--   2         | Борис       | 400    | 2     -- накопленный вес: 250 + 400 = 650
--   4         | Галина      | 150    | 4     -- накопленный вес: 1000 + 150 = 1150 (> 1000, перегруз)
--
-- Ожидаемый результат:
--   person_name
--   -----------
--   Виктор
WITH prec_sum AS
(SELECT q.person_id,
     q.person_name,
     q.weight,
     q.turn turn,
     CASE WHEN
         SUM(q.weight) OVER (ORDER BY turn ASC) > 1000
         THEN 1 ELSE 0
    END sum_weight
FROM queue q)

SELECT
    ps.person_name person_name
FROM prec_sum ps
WHERE ps.sum_weight = 0
ORDER BY ps.turn DESC
LIMIT 1;

-- Альтернативный вариант (без CASE и лишних колонок в CTE):
-- WITH running AS (
--     SELECT
--         person_name,
--         turn,
--         SUM(weight) OVER (
--             ORDER BY turn ASC
--             ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
--         ) AS total_weight
--     FROM queue
-- )
-- SELECT person_name
-- FROM running
-- WHERE total_weight <= 1000
-- ORDER BY turn DESC
-- LIMIT 1;
