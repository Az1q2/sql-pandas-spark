-- Задача 14: Конверсия пользователя vs конверсия его группы (A/B-метрики)
-- Условие: для каждого пользователя вывести:
--            - user_cr           — личная конверсия (conversions / sessions), округлённая до 4 знаков;
--                                  если sessions = 0, вернуть NULL (без ошибки деления на 0!);
--            - group_cr          — общая конверсия его группы (A или B):
--                                  сумма всех conversions группы / сумма всех sessions группы
--                                  (НЕ среднее пользовательских конверсий!), округлённая до 4 знаков;
--            - is_above_group_cr — TRUE, если user_cr > group_cr; FALSE, если <=;
--                                  NULL, если user_cr IS NULL.
-- Поля результата: user_id, ab_group, user_cr, group_cr, is_above_group_cr.
-- Сортировка: user_id ASC.
-- Схема: ab_log(user_id, ab_group, sessions, conversions).
--
-- Паттерн: отношение сумм (weighted ratio) через 2 оконные SUM() + NULLIF от деления на 0
--          + сравнение неокруглённых значений в CTE.
--
-- Нюансы:
--   1. Почему SUM(conversions) / SUM(sessions), а не AVG(user_cr):
--      AVG от личных конверсий даёт всем пользователям равный вес — в группе A это (0.10 + 1.00)/2 = 0.55
--      вместо реальной конверсии группы 11 / 101 = 0.1089.
--   2. Почему нужны два отдельных OVER w:
--      каждая оконная функция в SQL требует собственного OVER (...);
--      вынос WINDOW w AS (PARTITION BY al.ab_group) избавляет от дублирования.
--   3. NULLIF(..., 0) всегда оборачивает итоговый знаменатель:
--      al.sessions в user_cr и SUM(al.sessions) OVER w в group_cr
--      (если в группе есть корректировки +5 и -5, NULLIF снаружи всё равно поймает 0).
--   4. Сравниваем user_cr > group_cr ДО ROUND(..., 4):
--      округление может скрыть небольшую разницу на граничных числах (0.10891 vs 0.10894).
--      При user_cr IS NULL сравнение NULL > group_cr само возвращает NULL.
--   5. Множитель 1.0 защищает от целочисленного деления в PostgreSQL.
--
-- Входная таблица ab_log:
--   user_id | ab_group | sessions | conversions
--   --------+----------+----------+------------
--   1       | A        | 100      | 10   -- user_cr = 0.1000
--   2       | A        | 0        | 0    -- sessions = 0 -> user_cr = NULL!
--   3       | A        | 1        | 1    -- user_cr = 1.0000
--   --------+----------+----------+------------
--   4       | B        | 50       | 10   -- user_cr = 0.2000
--   5       | B        | 50       | 5    -- user_cr = 0.1000
--
--   (Группа A: sum_conv = 11, sum_sess = 101 -> group_cr = 0.1089)
--   (Группа B: sum_conv = 15, sum_sess = 100 -> group_cr = 0.1500)
--
-- Ожидаемый результат:
--   user_id | ab_group | user_cr | group_cr | is_above_group_cr
--   --------+----------+---------+----------+------------------
--   1       | A        | 0.1000  | 0.1089   | false
--   2       | A        | NULL    | 0.1089   | NULL
--   3       | A        | 1.0000  | 0.1089   | true
--   4       | B        | 0.2000  | 0.1500   | true
--   5       | B        | 0.1000  | 0.1500   | false

WITH ucr_grcr AS (SELECT
    al.user_id user_id,
    al.ab_group ab_group,
    1.0 * al.conversions / NULLIF(al.sessions, 0) user_cr,
    1.0 * SUM(al.conversions) OVER w
        / NULLIF(SUM(al.sessions) OVER w, 0) group_cr
FROM ab_log al
WINDOW w AS (PARTITION BY al.ab_group)
)
SELECT
    user_id,
    ab_group,
    ROUND(user_cr, 4) user_cr,
    ROUND(group_cr, 4) group_cr,
    user_cr > group_cr is_above_group_cr
FROM ucr_grcr
ORDER BY user_id ASC;