from decimal import Decimal

import pytest
from pydantic import ValidationError

from modelos import (
    EstadoPedido,
    LineaPedidoSolicitada,
    Pedido,
    PedidoSolicitado,
    Producto,
    ProductoNuevo,
)


def _datos_producto(modelo_producto):
    datos = {
        "sku": "CAB-001",
        "nombre": "Cable USB-C",
        "descripcion": "Cable de carga",
        "precio": Decimal("12.50"),
        "stock": 10,
    }
    if modelo_producto is Producto:
        datos["producto_id"] = 1
    return datos


def _datos_pedido(estado=EstadoPedido.PENDIENTE):
    return {
        "pedido_id": 1,
        "cliente_id": "canal:123",
        "estado": estado,
        "lineas": [
            {
                "pedido_item_id": 1,
                "producto_id": 1,
                "cantidad": 2,
                "precio_unitario": Decimal("12.50"),
            }
        ],
    }


@pytest.mark.parametrize("modelo_producto", [ProductoNuevo, Producto])
def test_producto_valido_acepta_datos_de_catalogo(modelo_producto):
    producto = modelo_producto(**_datos_producto(modelo_producto))

    assert producto.sku == "CAB-001"
    assert producto.precio == Decimal("12.50")
    assert producto.stock == 10


@pytest.mark.parametrize("modelo_producto", [ProductoNuevo, Producto])
@pytest.mark.parametrize("campo", ["sku", "nombre", "descripcion"])
def test_producto_rechaza_campos_textuales_vacios(modelo_producto, campo):
    datos = _datos_producto(modelo_producto)
    datos[campo] = "   "

    with pytest.raises(ValidationError):
        modelo_producto(**datos)


@pytest.mark.parametrize("modelo_producto", [ProductoNuevo, Producto])
def test_producto_rechaza_stock_negativo(modelo_producto):
    datos = _datos_producto(modelo_producto)
    datos["stock"] = -1

    with pytest.raises(ValidationError):
        modelo_producto(**datos)


@pytest.mark.parametrize("modelo_producto", [ProductoNuevo, Producto])
def test_producto_acepta_stock_cero(modelo_producto):
    datos = _datos_producto(modelo_producto)
    datos["stock"] = 0

    producto = modelo_producto(**datos)

    assert producto.stock == 0


@pytest.mark.parametrize("modelo_producto", [ProductoNuevo, Producto])
@pytest.mark.parametrize(
    "precio",
    [Decimal("-1.00"), Decimal("1.234"), Decimal("-1.234")],
)
def test_producto_rechaza_precio_negativo_o_con_mas_de_dos_decimales(
    modelo_producto, precio
):
    datos = _datos_producto(modelo_producto)
    datos["precio"] = precio

    with pytest.raises(ValidationError):
        modelo_producto(**datos)


@pytest.mark.parametrize("producto_id", [0, -1])
def test_producto_rechaza_id_no_positivo(producto_id):
    datos = _datos_producto(Producto)
    datos["producto_id"] = producto_id

    with pytest.raises(ValidationError):
        Producto(**datos)


@pytest.mark.parametrize("cantidad", [0, -1, 51])
def test_solicitud_pedido_rechaza_cantidades_fuera_del_rango(cantidad):
    with pytest.raises(ValidationError):
        LineaPedidoSolicitada(producto_id=1, cantidad=cantidad)


@pytest.mark.parametrize("cantidad", [1, 50])
def test_solicitud_pedido_acepta_limites_de_cantidad(cantidad):
    linea = LineaPedidoSolicitada(producto_id=1, cantidad=cantidad)

    assert linea.cantidad == cantidad


def test_solicitud_pedido_solo_admite_producto_y_cantidad():
    with pytest.raises(ValidationError):
        PedidoSolicitado(
            lineas=[
                {
                    "producto_id": 1,
                    "cantidad": 2,
                    "precio_unitario": Decimal("12.50"),
                    "total": Decimal("25.00"),
                }
            ]
        )

    with pytest.raises(ValidationError):
        PedidoSolicitado(
            cliente_id="canal:123",
            lineas=[{"producto_id": 1, "cantidad": 2}],
        )


def test_solicitud_pedido_rechaza_productos_repetidos():
    with pytest.raises(ValidationError):
        PedidoSolicitado(
            lineas=[
                {"producto_id": 1, "cantidad": 1},
                {"producto_id": 1, "cantidad": 2},
            ]
        )


@pytest.mark.parametrize("estado", list(EstadoPedido))
def test_pedido_acepta_estados_definidos(estado):
    pedido = Pedido(**_datos_pedido(estado))

    assert pedido.estado is estado


def test_pedido_usa_estado_pendiente_por_defecto():
    datos = _datos_pedido()
    datos.pop("estado")

    pedido = Pedido(**datos)

    assert pedido.estado is EstadoPedido.PENDIENTE


def test_pedido_rechaza_estado_no_definido():
    datos = _datos_pedido("en_proceso")

    with pytest.raises(ValidationError):
        Pedido(**datos)


def test_pedido_calcula_subtotal_y_total_con_decimal():
    datos = _datos_pedido()
    datos["lineas"].append(
        {
            "pedido_item_id": 2,
            "producto_id": 2,
            "cantidad": 1,
            "precio_unitario": Decimal("0.25"),
        }
    )

    pedido = Pedido(**datos)

    assert pedido.lineas[0].subtotal == Decimal("25.00")
    assert pedido.total == Decimal("25.25")


def test_pedido_no_acepta_total_proporcionado():
    datos = _datos_pedido()
    datos["total"] = Decimal("0.01")

    with pytest.raises(ValidationError):
        Pedido(**datos)


def test_pedido_rechaza_productos_repetidos():
    datos = _datos_pedido()
    datos["lineas"].append(
        {
            "pedido_item_id": 2,
            "producto_id": 1,
            "cantidad": 1,
            "precio_unitario": Decimal("12.50"),
        }
    )

    with pytest.raises(ValidationError):
        Pedido(**datos)
