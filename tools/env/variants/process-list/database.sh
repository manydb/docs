#!/usr/bin/env bash
# The MySQL user shop_app, whose sessions are the only ones in its process list.
set -euo pipefail
sql() { ${DOCKER:-docker} exec -i manydb-test-mysql-1 mysql -uroot -proot 2>/dev/null; }
case $1 in
  up) echo "DROP USER IF EXISTS shop_app@'%'; CREATE USER shop_app@'%' IDENTIFIED BY 'shop_app'; GRANT ALL ON shop.* TO shop_app@'%'" | sql;;
  down) echo "DROP USER IF EXISTS shop_app@'%'" | sql;;
esac
