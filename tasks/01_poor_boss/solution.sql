-- Задача 01: Бедный начальник (аналог LeetCode #181)
-- Условие: вывести имена сотрудников, получающих большую зарплату,
--          чем их НЕПОСРЕДСТВЕННЫЙ руководитель.
-- Поля результата: name.
-- Схема: employees(id, department_id, chief_id, name, salary).
--
-- Паттерн: Self Join (таблица сама с собой на 1 уровень — прямой начальник).
--
-- Нюансы:
--   1. Почему хватает обычного Self Join: в условии "непосредственный руководитель"
--   2. e.salary > m.salary в ON vs WHERE: здесь INNER JOIN, поэтому планировщик
--      PostgreSQL (и Spark) выполнит запрос одинаково. Пишем в WHERE просто для читаемости.
--   3. Директор (chief_id IS NULL): NULL = m.id даёт UNKNOWN, поэтому в INNER JOIN
--      он отсекается сам — сравнивать его не с кем, это правильно.
--   4. Если у e или m зарплата NULL -> e.salary > m.salary даст UNKNOWN (не попадёт в ответ).
--   5. Строгое '>' (в условии "большую", не "больше или равно").
--   6. НЕ ставим DISTINCT e.name: два разных сотрудника могут быть тёзками.

SELECT e.name
FROM employees AS e
INNER JOIN employees AS m
        ON e.chief_id = m.id
WHERE e.salary > m.salary;
