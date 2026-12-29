-- Задача 11: Вторая по величине уникальная зарплата (аналог LeetCode #176)
-- Условие: вывести ВТОРУЮ по величине УНИКАЛЬНУЮ зарплату в таблице employees.
--          Если второй уникальной зарплаты нет (например, в таблице 1 сотрудник
--          или у всех одинаковая зарплата), вернуть ОДНУ строку со значением NULL
--          (а НЕ пустую таблицу!).
-- Поля результата: second_highest_salary.
-- Схема: employees(id, salary).
--
-- Паттерн: 2-й максимум с гарантированным NULL при отсутствии —
--          DENSE_RANK() OVER (ORDER BY salary DESC NULLS LAST) + MAX(salary) без GROUP BY.
--
-- Нюансы:
--   1. Почему MAX(salary) без GROUP BY возвращает 1 строку с NULL, а не 0 строк:
--      агрегатная функция без GROUP BY на пустом результате (WHERE rnk = 2 ничего не нашёл)
--      всегда возвращает ровно одну строку со значением NULL.
--   2. Почему нужен NULLS LAST (в PostgreSQL при DESC по умолчанию стоит NULLS FIRST):
--      на данных (NULL, 200000, 150000):
--        * без NULLS LAST -> NULL получит ранг 1, 200000 получит ранг 2 (неверный ответ 200000!)
--        * с NULLS LAST   -> 200000 получит ранг 1, 150000 получит ранг 2, NULL уйдёт в конец.
--   3. Почему DENSE_RANK(), а не RANK() и не ROW_NUMBER():
--      при дубле максимума (200000, 200000, 150000) именно DENSE_RANK() даст 150000 ранг 2.
--   4. Короткая альтернатива (для строго 2-го места):
--      SELECT (SELECT DISTINCT salary FROM employees
--              ORDER BY salary DESC NULLS LAST LIMIT 1 OFFSET 1) AS second_highest_salary;
--
-- Пример 1 (есть вторая уникальная зарплата):
--   id | salary
--   ---+-------
--   1  | 200000
--   2  | 200000  -- дубль максимума!
--   3  | 150000  -- вторая уникальная зарплата -> ответ
--   4  | 100000
--
--   Ожидаемый результат (Пример 1):
--   second_highest_salary
--   ---------------------
--   150000
--
-- Пример 2 (все зарплаты одинаковые — второй нет!):
--   id | salary
--   ---+-------
--   1  | 200000
--   2  | 200000
--
--   Ожидаемый результат (Пример 2 — ОДНА строка с NULL, не 0 строк!):
--   second_highest_salary
--   ---------------------
--   NULL

SELECT
    MAX(rn.salary) AS second_highest_salary
FROM (SELECT
        e.salary salary,
        DENSE_RANK() OVER(ORDER BY e.salary DESC NULLS LAST) second_highest_salaty
    FROM employees e) rn
WHERE second_highest_salaty = 2;
