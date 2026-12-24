# "Shop (MySQL)" logs in as a user of its own, so that the process list has only the sessions of the picture:
#   CREATE USER shop_app@'%' IDENTIFIED BY 'shop_app'; GRANT ALL ON shop.* TO shop_app@'%';  and DROP USER shop_app@'%' afterwards
/name = "Shop (MySQL)"/,/^$/ s/"root"/"shop_app"/
