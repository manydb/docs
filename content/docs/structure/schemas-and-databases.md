---
title: Schemas and databases
description: Create, rename and drop schemas and databases, switch the active schema, and show or hide system schemas.
weight: 50
---

**Switch schema** with {{< key "s" >}} in the sidebar (the picker lists the schemas of the current database); **open another database** of the same connection with {{< key "C-d k" >}} (`open_database`), which switches this workspace to it and closes all its tabs; [you are asked first](../../connections/sessions-and-databases/#change-the-database) when that would lose something. To keep the tabs of both databases, open a second session first ({{< key "C-d n" >}}, `new_session`) and switch database there.

**Create** a schema with {{< key "C-d M-n" >}} (`new_schema`) in the sidebar or from the **+** menu; create a database from the same menu, with encoding and collation fields on engines that take them. **Rename** and **drop** are in the database picker's menu and the sidebar menu. Dropping a schema asks for its name and whether to cascade; dropping a database requires typing its name, and {{< key "Enter" >}} never confirms it. Every statement is previewed and goes through safe mode.

System schemas (`pg_catalog`, `information_schema`, SQL Server's `sys`) are hidden unless `[sidebar] load_system_schemas` is on, see [System schemas](../../workspace/sidebar/#system-schemas). MySQL's `mysql`, `sys` and `performance_schema` are databases, which the database picker always lists. On ClickHouse switching the database issues `USE`; on Redis it lists the db indexes, `0` to `15` unless the server is set up otherwise, and opens the one you pick.
