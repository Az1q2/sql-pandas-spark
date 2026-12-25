-- Задача 03: Преподаватели выпускных классов (аналог LeetCode #1045)
-- Условие: вывести идентификаторы преподавателей, у которых есть хотя бы одно
--          занятие в КАЖДОМ одиннадцатом классе.
-- Поля результата: teacher.
-- Схема: class(id, name), teacher(id, first_name, middle_name, last_name),
--        schedule(id, date, class, number_pair, teacher, subject, classroom).
--
-- Паттерн: "все элементы из подмножества справочника"
--          -> GROUP BY + HAVING COUNT(DISTINCT key) = total.
--
-- Нюансы:
--   1. НЕ хардкодить число классов (например, >= 3): если откроют 11Г, запрос сломается.
--      Общее число считаем динамически через (SELECT COUNT(*) FROM classes_11).
--   2. CTE classes_11 не даёт дублировать фильтр LIKE '11%' в двух местах.
--   3. Обязателен COUNT(DISTINCT s.class), а не COUNT(*):
--      4 урока в одном 11А дадут COUNT(*) = 4, но уникальных классов всего 1!
--   4. LIKE '11%' точнее '%11%' (не цепляет 11 не в начале строки) и без '%' в начале
--      может использовать индекс. У цифр нет регистра -> LIKE вместо ILIKE.
--   5. Равенство '=' вместо '>=': после JOIN с classes_11 уникальных 11-х классов
--      у учителя не может стать больше, чем всего 11-х классов в справочнике.
--   6. Таблица teacher не нужна: все данные (teacher, class) уже есть в schedule.

WITH classes_11 AS (
    SELECT id
    FROM class
    WHERE name LIKE '11%'
)
SELECT s.teacher
FROM schedule AS s
INNER JOIN classes_11 AS c
        ON c.id = s.class
GROUP BY s.teacher
HAVING COUNT(DISTINCT s.class) = (SELECT COUNT(*) FROM classes_11);
