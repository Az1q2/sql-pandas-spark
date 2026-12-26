-- Задача 06: Топ-2 уникальных зарплат в каждом отделе (аналог LeetCode #185)
-- Условие: вывести всех сотрудников, чья зарплата входит в топ-2 УНИКАЛЬНЫХ зарплат
--          своего отдела. При ничьей на 1-м или 2-м месте выводим ВСЕХ.
-- Поля результата: department, employee, salary.
-- Сортировка: department ASC, salary DESC, employee ASC.
-- Схема: departments(id, name), employees(id, name, salary, dept_id).
--
-- Паттерн: Top-N по уникальным значениям внутри каждой группы
--          (DENSE_RANK() OVER (PARTITION BY ... ORDER BY ...) + фильтр в CTE / подзапросе).
--
-- Нюансы:
--   1. Почему DENSE_RANK(), а не RANK() и не ROW_NUMBER() — именно он даёт "УНИКАЛЬНЫХ":
--      на отделе Аналитика (200000, 200000, 150000, 120000):
--        ROW_NUMBER() -> 1, 2, 3, 4  (Анна и Иван; Ольга с 150000 теряется)
--        RANK()       -> 1, 1, 3, 4  (пропускает ранг 2 после ничьей; Ольга снова теряется)
--        DENSE_RANK() -> 1, 1, 2, 3  (нумерует именно уникальные зарплаты без дырок ->
--                                     Анна, Иван и Ольга попадают в топ-2)
--   2. Почему нужен CTE (или подзапрос):
--      в SQL оконные функции вычисляются ПОСЛЕ WHERE и GROUP BY (до ORDER BY), поэтому
--      отфильтровать DENSE_RANK() <= 2 прямо в том же WHERE нельзя (в PostgreSQL нет QUALIFY).
--   3. Почему PARTITION BY e.dept_id, а не d.name:
--      разные отделы теоретически могут иметь одинаковое название — безопаснее бить по id.
--   4. Почему нельзя обойтись ORDER BY ... LIMIT 2 (в отличие от задачи 05):
--      LIMIT режет ОДИН общий топ по всей таблице, а здесь нужен топ-2 внутри КАЖДОГО отдела.
--   5. Нюанс с NULL в PostgreSQL:
--      при ORDER BY e.salary DESC значения NULL по умолчанию идут ПЕРВЫМИ (NULLS FIRST).
--      Если зарплата может быть NULL, нужно писать ORDER BY e.salary DESC NULLS LAST,
--      иначе NULL получит ранг 1 и вытеснит реальные зарплаты.
--   6. Вторичная сортировка employee ASC фиксирует порядок строк при одинаковой зарплате.
--
-- Ожидаемый результат на тестовых данных:
--   Аналитика  | Анна    | 200000
--   Аналитика  | Иван    | 200000
--   Аналитика  | Ольга   | 150000
--   Разработка | Мария   | 250000
--   Разработка | Дмитрий | 180000
--   Разработка | Сергей  | 180000

WITH W AS (
    SELECT
        d.name dep_name,
        e.name emp_name,
        e.salary salary,
        DENSE_RANK() OVER (PARTITION BY e.dept_id ORDER BY e.salary DESC) top2
    FROM employees e
    JOIN departments d on d.id = e.dept_id

)
SELECT
    w.dep_name department,
    w.emp_name employee,
    w.salary salary
FROM W w
WHERE w.top2 <= 2
ORDER BY department ASC, salary DESC, employee ASC