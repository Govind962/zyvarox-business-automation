-- SQLite. The input is one row per accepted submission, in UTC.
-- At exactly 24 hours an unanswered request enters the call queue.
WITH ages AS (
    SELECT id, form, category, state, received, first_reply,
           CAST(strftime('%s', :as_of) AS INTEGER) - strftime('%s', received) AS age_s,
           CAST(strftime('%s', first_reply) AS INTEGER) - strftime('%s', received) AS reply_s
    FROM submissions
    WHERE received <= :as_of
)
SELECT id, category, age_s / 3600.0 AS age_hours,
       CASE
           WHEN form = 'careers' THEN 'hiring'
           WHEN state = 'spam' THEN 'review'
           WHEN first_reply IS NOT NULL AND first_reply <= :as_of
               THEN CASE WHEN reply_s <= 86400 THEN 'on_time' ELSE 'late' END
           WHEN age_s >= 86400 THEN 'due'
           ELSE 'waiting'
       END AS bucket
FROM ages
ORDER BY age_s DESC, id;
