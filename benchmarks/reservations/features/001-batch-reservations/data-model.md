# Modelo persistido

| Tabla | Campo | Tipo | Restricción |
|---|---|---|---|
| orders | id | TEXT | PK, clave no vacía |
| orders | cancelled | INTEGER | NOT NULL, 0/1, default 0 |
| order_items | order_id | TEXT | FK orders, PK compuesta |
| order_items | sku | TEXT | FK stock, PK compuesta |
| order_items | qty | INTEGER | NOT NULL, > 0 |

No PII. Las filas se mantienen tras cancelar para preservar idempotencia.
