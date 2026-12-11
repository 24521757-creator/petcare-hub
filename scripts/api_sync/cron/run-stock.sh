#!/bin/sh
printf '[%s] START sync_products_stock.py\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
/usr/local/bin/python /app/sync_products_stock.py --input /app/cron/products_demo.json --log-file /proof/sync.log
status=$?
printf '[%s] END exit=%s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$status"
exit "$status"
