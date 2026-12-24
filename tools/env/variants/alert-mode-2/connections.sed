# "Shop (Postgres)" in safe mode alert2
/name = "Shop (Postgres)"/a\
  safe_mode = "alert2"
# and "Shop prod replica" takes writes, so that it asks and does not refuse
/name = "Shop prod replica"/,/^$/ s/read_only = true/read_only = false/
