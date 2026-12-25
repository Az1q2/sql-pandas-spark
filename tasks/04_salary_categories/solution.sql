-- Задача 04: Категории зарплат (аналог LeetCode #1907)
-- Условие: посчитать число сотрудников в каждой из 3 категорий зарплат:
--          - 'Низкая зарплата':  income < 20000
--          - 'Средняя зарплата': 20000 <= income <= 50000
--          - 'Высокая зарплата': income > 50000
--          Если в какой-то категории 0 человек, она ВСЁ РАВНО должна быть в ответе с count = 0.
--          Отсортировать по count по убыванию.
-- Поля результата: category, count.
-- Схема: employees_income(id, income).
--
-- Паттерн: фиксированный набор категорий (сохранение нулевых групп) + COUNT(*).
--
-- Нюансы:
--   1. Почему ломается вариант UNION ALL с 'Средняя зарплата' + GROUP BY:
--      если подходящих строк нет, соответствующий SELECT вернёт 0 строк,
--      и категория с нулём полностью пропадёт из результата.
--   2. Почему работает COUNT(*) внутри каждого SELECT (без GROUP BY):
--      такой запрос ВСЕГДА возвращает ровно 1 строку — даже при пустом WHERE даст count = 0.
--   3. UNION ALL (а не UNION): строки точно не совпадают, лишняя проверка дублей не нужна.
--   4. ORDER BY в конце относится ко всей склеенной таблице UNION ALL целиком.
--   5. Производительность: UNION ALL делает 3 прохода по таблице.
--      На огромной таблице быстрее 1 проход — через VALUES + LEFT JOIN с CASE WHEN:
--        WITH cats(category) AS (
--            VALUES ('Низкая зарплата'), ('Средняя зарплата'), ('Высокая зарплата')
--        ), labeled AS (
--            SELECT CASE
--                       WHEN income < 20000 THEN 'Низкая зарплата'
--                       WHEN income BETWEEN 20000 AND 50000 THEN 'Средняя зарплата'
--                       WHEN income > 50000 THEN 'Высокая зарплата'
--                   END AS category
--            FROM employees_income
--        )
--        SELECT c.category, COUNT(l.category) AS count
--        FROM cats c LEFT JOIN labeled l ON l.category = c.category
--        GROUP BY c.category
--        ORDER BY count DESC;
--   6. NULL в income: сравнения <, BETWEEN, > дают UNKNOWN и не попадают ни в одну категорию.
--   7. BETWEEN 20000 AND 50000 включает обе границы (20000 и 50000 попадают в среднюю).

SELECT 'Низкая зарплата' AS category,
       COUNT(*) AS count
FROM employees_income
WHERE income < 20000

UNION ALL

SELECT 'Средняя зарплата' AS category,
       COUNT(*) AS count
FROM employees_income
WHERE income BETWEEN 20000 AND 50000

UNION ALL

SELECT 'Высокая зарплата' AS category,
       COUNT(*) AS count
FROM employees_income
WHERE income > 50000

ORDER BY count DESC;
