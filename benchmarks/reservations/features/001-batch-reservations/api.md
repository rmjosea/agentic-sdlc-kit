# API local

- `reserve_order(key: str, items: list[tuple[str, int]]) -> str`: clave y SKUs no vacíos, cantidades enteras positivas (no bool), una línea por SKU. Devuelve key. ValueError para entrada inválida; OutOfStock para inventario insuficiente; Conflict para clave cancelada o payload distinto.
- `cancel_order(key: str) -> None`: restaura exactamente una vez; Conflict para clave desconocida y ValueError para clave inválida.
