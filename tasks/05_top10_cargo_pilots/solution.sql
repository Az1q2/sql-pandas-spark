-- Задача 05: ТОП-10 капитанов грузовых авиаперевозок
-- Условие: вывести 10 капитанов (first_pilot_id), совершивших наибольшее количество
--          грузовых рейсов (cargo_flg = 1) в 2022 году.
--          Сортировка: по убыванию числа полётов, затем по имени пилота по возрастанию.
-- Поля результата: name.
-- Схема: pilots(pilot_id, name, age),
--        flights(flight_id, first_pilot_id, second_pilot_id, plane_id, flight_dt, destination),
--        planes(plane_id, cargo_flg, quantity).
--
-- Паттерн: фильтрация + JOIN справочников + GROUP BY + ORDER BY с вторичной сортировкой + LIMIT.
--
-- Нюансы:
--   1. Почему не нужна оконная функция (ROW_NUMBER / DENSE_RANK):
--      нужен ОДИН общий топ-10 по всей таблице (не внутри групп) с однозначной вторичной
--      сортировкой по имени -> обычный ORDER BY ... LIMIT 10 проще и быстрее.
--   2. Почему лучше диапазон дат, а не EXTRACT(YEAR FROM f.flight_dt) = 2022:
--      индекс по flight_dt хранит сами даты. При обёртке колонки в функцию EXTRACT(...)
--      PostgreSQL не может использовать обычный индекс и вынужден сканировать всю таблицу.
--      Диапазон >= '2022-01-01' AND < '2023-01-01' использует индекс и берёт весь 2022 год
--      до последней миллисекунды (в отличие от BETWEEN '2022-01-01' AND '2022-12-31' на TIMESTAMP!).
--   3. GROUP BY p.pilot_id, p.name (обязательно вместе с pilot_id!):
--      если сгруппировать только по name, два разных капитана-тёзки склеятся в одного.
--   4. Джойним строго по first_pilot_id (по условию это капитан, не second_pilot_id).
--   5. Вторичная сортировка p.name ASC делает порядок детерминированным при равенстве полётов.
--   6. Алиас 'p' вместо 'pi' — в PostgreSQL существует встроенная функция PI().

SELECT p.name
FROM pilots AS p
INNER JOIN flights AS f
        ON p.pilot_id = f.first_pilot_id
INNER JOIN planes AS pl
        ON f.plane_id = pl.plane_id
WHERE pl.cargo_flg = 1
  AND f.flight_dt >= '2022-01-01'
  AND f.flight_dt <  '2023-01-01'
GROUP BY p.pilot_id, p.name
ORDER BY COUNT(*) DESC, p.name ASC
LIMIT 10;
