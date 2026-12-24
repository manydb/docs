# "Shop (MySQL)" logs in as the user of database.sh, so that the process list has only the sessions of the picture.
/name = "Shop (MySQL)"/,/^$/ s/"root"/"shop_app"/
