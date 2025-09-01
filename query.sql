SELECT geo, 
      variation, 
      SUM(impressions) as total_impressions,
      SUM(clicks) as total_clicks,
      ROUND(SUM(clicks) * 100.0 / SUM(impressions),1) as ctr,
      ROUND(SUM(profit),2) AS total_profit,
      ROUND(SUM(profit)/ SUM(clicks),2) AS profit_per_click,
      SUM(CASE WHEN profit > 0 THEN 1 ELSE 0 END) as conversion_proxy,
      ROUND(SUM(CASE WHEN profit > 0 THEN 1 ELSE 0 END)*100/SUM(clicks),2) as conversion_rate_proxy,
      ROUND(SUM(profit) / SUM(impressions), 2) AS profit_per_impression,
      ROUND(SUM(profit) / SUM(spend), 2) AS roi
FROM ad-performance-test.dataset_ad_performance_test.ad_performance_test
GROUP BY geo, variation
ORDER BY geo, variation DESC;