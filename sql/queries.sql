-- 1. Список страховых заявок.
SELECT id, claimant, policy_type, status, created_at
FROM claims
ORDER BY created_at DESC;

-- 2. Список видов страхования.
SELECT code, name, description
FROM policies
ORDER BY name;

-- 3. Список выплат.
SELECT id, claim_id, amount, paid_at
FROM payments
ORDER BY paid_at DESC;

-- 4. Поиск заявок по статусу.
SELECT id, claimant, status
FROM claims
WHERE status = ?;

-- 5. Поиск заявок по виду страхования.
SELECT id, claimant, incident_date
FROM claims
WHERE policy_type = ?;

-- 6. Заявки с названием вида страхования.
SELECT c.id, c.claimant, p.name AS policy_name, c.status
FROM claims AS c
JOIN policies AS p ON p.code = c.policy_type
ORDER BY c.created_at DESC;

-- 7. Выплаты с данными заявителя.
SELECT p.id, p.amount, p.paid_at, c.id AS claim_id, c.claimant
FROM payments AS p
JOIN claims AS c ON c.id = p.claim_id
ORDER BY p.paid_at DESC;

-- 8. Общее количество заявок.
SELECT COUNT(*) AS claim_count
FROM claims;

-- 9. Средний размер выплаты.
SELECT AVG(amount) AS average_payment
FROM payments;

-- 10. Количество заявок по статусам.
SELECT status, COUNT(*) AS claim_count
FROM claims
GROUP BY status
ORDER BY claim_count DESC;

-- 11. Количество заявок по видам страхования.
SELECT p.name AS policy_name, COUNT(c.id) AS claim_count
FROM policies AS p
LEFT JOIN claims AS c ON c.policy_type = p.code
GROUP BY p.code, p.name
ORDER BY claim_count DESC, p.name;

-- 12. Виды страхования, по которым зарегистрировано больше одной заявки.
SELECT p.name AS policy_name, COUNT(c.id) AS claim_count
FROM policies AS p
JOIN claims AS c ON c.policy_type = p.code
GROUP BY p.code, p.name
HAVING COUNT(c.id) > 1
ORDER BY claim_count DESC;
