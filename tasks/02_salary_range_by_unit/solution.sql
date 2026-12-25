-- Задача 02: Зарплатный диапазон по отделам
-- Условие: вывести минимальную и максимальную зарплату по каждому отделу,
--          исключая уволенных сотрудников. Отсортировать по unit_id по возрастанию.
-- Поля результата: unit_id, min_salary, max_salary.
-- Схема: units(id, name), employees(id, unit_id, salary, fired).
--
-- Паттерн: фильтрация + GROUP BY + агрегаты MIN/MAX.
--
-- Нюансы:
--   1. Если бы требовалось показать и пустые отделы (без активных сотрудников),
--      понадобился бы: units u LEFT JOIN employees e ON u.id = e.unit_id AND e.fired = 0
--      (условие fired = 0 именно в ON, иначе WHERE выкинет пустые отделы!).
--   2. Для INNER JOIN (если всё-таки джойнить units) фильтр fired = 0 в ON и в WHERE
--      даёт одинаковый план и скорость — в WHERE просто привычнее читать.
--   3. WHERE fired = 0 исключает и строки с fired IS NULL (если в данных бывают пропуски).
--   4. MIN и MAX игнорируют NULL в salary; если у всех сотрудников отдела salary NULL,
--      отдел останется в ответе с min_salary = NULL и max_salary = NULL.

SELECT unit_id,
       MIN(salary) AS min_salary,
       MAX(salary) AS max_salary
FROM employees
WHERE fired = 0
GROUP BY unit_id
ORDER BY unit_id;
