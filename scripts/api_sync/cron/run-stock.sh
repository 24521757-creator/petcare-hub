#!/bin/sh
stamp=$(date -u '+%Y%m%dT%H%M%SZ')
printf '[%s] START report_stock.py\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
/usr/local/bin/python /app/report_stock.py --csv "/proof/stock-${stamp}.csv"
status=$?
printf '[%s] END exit=%s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$status"
exit "$status"
