-- Задача 09: Retention Day-1 по когортам регистрации
-- Условие: для каждой даты регистрации (reg_date) посчитать:
--            - cohort_size      — сколько пользователей зарегистрировалось в этот день;
--            - retained_d1      — сколько из них совершили хотя бы одно действие
--                                 ровно на СЛЕДУЮЩИЙ календарный день (reg_date + 1);
--            - retention_d1_pct — доля вернувшихся в процентах, округлённая до 2 знаков.
-- Поля результата: reg_date, cohort_size, retained_d1, retention_d1_pct.
-- Сортировка: reg_date ASC.
-- Схема:
--   registrations(user_id, reg_date)     — 1 строка на пользователя, reg_date: DATE.
--   activity(user_id, activity_date)     — возможны дубли в один день, activity_date: DATE.
--
-- Паттерн: когортный Retention Day-1 — LEFT JOIN с условием даты (reg_date + 1) в ON
--          + COUNT(DISTINCT) + защита от целочисленного деления (100.0 *).
--
-- Нюансы:
--   1. Почему LEFT JOIN, а не INNER JOIN:
--      user_id = 3 вообще не имеет строк в activity, но обязан попасть в cohort_size (иначе 1/2 = 50% вместо 1/3 = 33.33%).
--   2. Почему a.activity_date = r.reg_date + 1 именно в ON, а не в WHERE:
--      фильтр по правой таблице в WHERE превратит LEFT JOIN в INNER JOIN и выкинет невернувшихся (user 2, 3, 5).
--   3. Почему COUNT(DISTINCT r.user_id) и COUNT(DISTINCT a.user_id):
--      user_id = 1 зашёл дважды 02.12 — без DISTINCT и числитель, и знаменатель раздуются (2/4 = 50%).
--      При этом COUNT(DISTINCT a.user_id) автоматически игнорирует NULL у невернувшихся.
--   4. Почему нельзя COUNT(DISTINCT r.reg_date):
--      после GROUP BY reg_date внутри каждой когорты дата всего одна -> вернуло бы 1 вместо 3.
--   5. В PostgreSQL 1 / 3 = 0 (целочисленное деление); множитель 100.0 переводит деление в дробное и сразу в проценты.
--   6. Альтернатива на огромных таблицах: сначала сделать DISTINCT (user_id, activity_date) в CTE
--      (или убрать дубли до JOIN), чтобы LEFT JOIN вообще не размножал строки.
--
-- Входная таблица registrations:
--   user_id | reg_date
--   --------+-----------
--   1       | 2026-12-01  -- вернулся 02.12 (x2 дубля!) -> ДА (считать 1 раз!)
--   2       | 2026-12-01  -- заходил 01.12 и 03.12 (на 02.12 нет) -> НЕТ
--   3       | 2026-12-01  -- вообще не заходил -> НЕТ (но в cohort_size ВХОДИТ!)
--   --------+-----------
--   4       | 2026-12-02  -- вернулся 03.12 -> ДА
--   5       | 2026-12-02  -- заходил только 02.12 -> НЕТ
--
-- Входная таблица activity:
--   user_id | activity_date
--   --------+--------------
--   1       | 2026-12-01
--   1       | 2026-12-02  -- D+1 для user 1 (1-й вход)
--   1       | 2026-12-02  -- D+1 для user 1 (2-й вход — дубль!)
--   2       | 2026-12-01
--   2       | 2026-12-03  -- это D+2 для user 2, не D+1!
--   4       | 2026-12-02
--   4       | 2026-12-03  -- D+1 для user 4
--   5       | 2026-12-02
--
-- Ожидаемый результат:
--   reg_date   | cohort_size | retained_d1 | retention_d1_pct
--   -----------+-------------+-------------+-----------------
--   2026-12-01 | 3           | 1           | 33.33
--   2026-12-02 | 2           | 1           | 50.00

SELECT
    r.reg_date reg_date,
    COUNT(DISTINCT r.user_id) cohort_size,
    COUNT(DISTINCT a.user_id) retained_d1,
    ROUND(100.0 * COUNT(DISTINCT a.user_id) / COUNT(DISTINCT r.user_id), 2) retention_d1_pct
FROM registrations r
LEFT JOIN activity a ON r.user_id = a.user_id and a.activity_date = r.reg_date + 1
GROUP BY reg_date
ORDER BY reg_date ASC

