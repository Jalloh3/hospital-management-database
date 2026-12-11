-- Q8. Where do inpatients come from? Admissions by home district.
-- Use: outreach planning and understanding referral distances.
SELECT district,
       COUNT(*)                                                    AS admissions,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)             AS share_pct,
       SUM(admission_type = 'Referral')                            AS referrals
FROM v_admission_details
GROUP BY district
ORDER BY admissions DESC;
