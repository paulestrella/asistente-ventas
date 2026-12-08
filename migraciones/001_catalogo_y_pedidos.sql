CREATE TABLE IF NOT EXISTS producto (
    producto_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sku TEXT NOT NULL,
    nombre TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    precio NUMERIC(12, 2) NOT NULL,
    stock INTEGER NOT NULL,
    CONSTRAINT producto_sku_unico UNIQUE (sku),
    CONSTRAINT producto_sku_no_vacio CHECK (btrim(sku) <> ''),
    CONSTRAINT producto_nombre_no_vacio CHECK (btrim(nombre) <> ''),
    CONSTRAINT producto_descripcion_no_vacia CHECK (btrim(descripcion) <> ''),
    CONSTRAINT producto_precio_no_negativo CHECK (precio >= 0),
    CONSTRAINT producto_stock_no_negativo CHECK (stock >= 0)
);

CREATE TABLE IF NOT EXISTS pedidos (
    pedido_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    cliente_id TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'pendiente',
    creado_en TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pedidos_cliente_id_no_vacio CHECK (btrim(cliente_id) <> ''),
    CONSTRAINT pedidos_estado_valido CHECK (
        estado IN ('pendiente', 'confirmado', 'cancelado', 'completado')
    )
);

CREATE TABLE IF NOT EXISTS pedido_items (
    pedido_item_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    pedido_id BIGINT NOT NULL
        REFERENCES pedidos (pedido_id) ON DELETE CASCADE,
    producto_id BIGINT NOT NULL
        REFERENCES producto (producto_id) ON DELETE RESTRICT,
    cantidad INTEGER NOT NULL,
    precio_unitario NUMERIC(12, 2) NOT NULL,
    CONSTRAINT pedido_items_cantidad_valida CHECK (cantidad BETWEEN 1 AND 50),
    CONSTRAINT pedido_items_precio_no_negativo CHECK (precio_unitario >= 0)
);

CREATE INDEX IF NOT EXISTS pedidos_cliente_id_idx
    ON pedidos (cliente_id);

CREATE INDEX IF NOT EXISTS pedido_items_producto_id_idx
    ON pedido_items (producto_id);

CREATE UNIQUE INDEX IF NOT EXISTS pedido_items_producto_unico_por_pedido_idx
    ON pedido_items (pedido_id, producto_id)
    WHERE cantidad > 0;

ALTER TABLE pedidos ENABLE ROW LEVEL SECURITY;
ALTER TABLE pedidos FORCE ROW LEVEL SECURITY;

-- La aplicación debe ejecutar SET LOCAL app.cliente_id dentro de cada transacción.
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_policies
        WHERE schemaname = current_schema()
          AND tablename = 'pedidos'
          AND policyname = 'pedidos_por_cliente'
    ) THEN
        CREATE POLICY pedidos_por_cliente ON pedidos
            FOR ALL
            USING (
                cliente_id = current_setting('app.cliente_id', true)
            )
            WITH CHECK (
                cliente_id = current_setting('app.cliente_id', true)
            );
    END IF;
END;
$$;

ALTER TABLE pedido_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE pedido_items FORCE ROW LEVEL SECURITY;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_policies
        WHERE schemaname = current_schema()
          AND tablename = 'pedido_items'
          AND policyname = 'pedido_items_por_cliente'
    ) THEN
        CREATE POLICY pedido_items_por_cliente ON pedido_items
            FOR ALL
            USING (
                EXISTS (
                    SELECT 1
                    FROM pedidos
                    WHERE pedidos.pedido_id = pedido_items.pedido_id
                )
            )
            WITH CHECK (
                EXISTS (
                    SELECT 1
                    FROM pedidos
                    WHERE pedidos.pedido_id = pedido_items.pedido_id
                )
            );
    END IF;
END;
$$;
