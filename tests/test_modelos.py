from decimal import Decimal

import pytest
from pydantic import ValidationError

from modelos import (
    LineaPedidoSolicitada,
    Modelo,
    Pedido,
    PedidoSolicitado,
    Producto,
    ProductoNuevo,
)


@pytest.mark.parametrize("modelo_producto", [ProductoNuevo, Producto])
def test_producto_valido_acepta_datos_de_catalogo(modelo_producto):
    producto = modelo_producto(
        producto_id=1,
        cantidad=1,
        sku="CAB-001",
        nombre="Cable USB-C",
        descripcion="Cable de carga",
        precio=Decimal("12.50"),
        stock=10,
    )

    assert producto.sku == "CAB-001"
    assert producto.precio == Decimal("12.50")
    assert producto.stock == 10


@pytest.mark.parametrize("modelo_producto", [ProductoNuevo, Producto])
@pytest.mark.parametrize("campo", ["sku", "nombre", "descripcion"])
def test_producto_rechaza_campos_textuales_vacios(modelo_producto, campo):
    datos = {
        "producto_id": 1,
        "cantidad": 1,
        "sku": "CAB-001",
        "nombre": "Cable USB-C",
        "descripcion": "Cable de carga",
        "precio": Decimal("12.50"),
        "stock": 10,
    }
    datos[campo] = "   "

    with pytest.raises(ValidationError):
        modelo_producto(**datos)


@pytest.mark.parametrize("modelo_producto", [ProductoNuevo, Producto])
def test_producto_rechaza_stock_negativo(modelo_producto):
    with pytest.raises(ValidationError):
        modelo_producto(
            producto_id=1,
            cantidad=1,
            sku="CAB-001",
            nombre="Cable USB-C",
            descripcion="Cable de carga",
            precio=Decimal("12.50"),
            stock=-1,
        )


@pytest.mark.parametrize("modelo_producto", [ProductoNuevo, Producto])
def test_producto_acepta_stock_cero(modelo_producto):
    producto = modelo_producto(
        producto_id=1,
        cantidad=1,
        sku="CAB-001",
        nombre="Cable USB-C",
        descripcion="Cable de carga",
        precio=Decimal("12.50"),
        stock=0,
    )

    assert producto.stock == 0


@pytest.mark.parametrize("modelo_producto", [ProductoNuevo, Producto])
@pytest.mark.parametrize(
    "precio",
    [Decimal("-1.00"), Decimal("1.234"), Decimal("-1.234")],
)
def test_producto_rechaza_precio_negativo_o_con_mas_de_dos_decimales(
    modelo_producto, precio
):
    with pytest.raises(ValidationError):
        modelo_producto(
            producto_id=1,
            cantidad=1,
            sku="CAB-001",
            nombre="Cable USB-C",
            descripcion="Cable de carga",
            precio=precio,
            stock=10,
        )


@pytest.mark.parametrize("cantidad", [0, -1, 51])
def test_solicitud_pedido_rechaza_cantidades_fuera_del_rango(cantidad):
    with pytest.raises(ValidationError):
        LineaPedidoSolicitada(producto_id=1, sku="CAB-001", cantidad=cantidad)


@pytest.mark.parametrize("cantidad", [1, 50])
def test_solicitud_pedido_acepta_limites_de_cantidad(cantidad):
    linea = LineaPedidoSolicitada(
        producto_id=1,
        sku="CAB-001",
        cantidad=cantidad,
    )

    assert linea.cantidad == cantidad


def test_solicitud_pedido_solo_admite_sku_y_cantidad():
    with pytest.raises(ValidationError):
        PedidoSolicitado(
            producto_id=1,
            cantidad=1,
            lineas=[
                {
                    "producto_id": 1,
                    "sku": "CAB-001",
                    "cantidad": 2,
                    "precio": Decimal("12.50"),
                    "total": Decimal("25.00"),
                }
            ]
        )

    with pytest.raises(ValidationError):
        PedidoSolicitado(
            producto_id=1,
            cantidad=1,
            cliente_id="canal:123",
            lineas=[
                {"producto_id": 1, "sku": "CAB-001", "cantidad": 2}
            ],
        )


def test_pedido_calcula_subtotales_y_total_con_decimal():
    pedido = Pedido(
        producto_id=1,
        cantidad=3,
        cliente_id="canal:123",
        lineas=[
            {
                "producto_id": 1,
                "sku": "CAB-001",
                "cantidad": 2,
                "precio_unitario": Decimal("12.50"),
            },
            {
                "producto_id": 2,
                "sku": "AD-001",
                "cantidad": 1,
                "precio_unitario": Decimal("0.25"),
            },
        ],
    )

    assert pedido.lineas[0].subtotal == Decimal("25.00")
    assert pedido.total == Decimal("25.25")


def test_pedido_no_acepta_total_proporcionado():
    with pytest.raises(ValidationError):
        Pedido(
            producto_id=1,
            cantidad=2,
            cliente_id="canal:123",
            lineas=[
                {
                    "producto_id": 1,
                    "sku": "CAB-001",
                    "cantidad": 2,
                    "precio_unitario": Decimal("12.50"),
                }
            ],
            total=Decimal("0.01"),
        )


@pytest.mark.parametrize("producto_id", [0, -1])
def test_modelo_rechaza_producto_id_no_positivo(producto_id):
    with pytest.raises(ValidationError):
        Modelo(producto_id=producto_id, cantidad=1)


@pytest.mark.parametrize("cantidad", [0, -1, 51])
def test_modelo_rechaza_cantidad_fuera_del_rango(cantidad):
    with pytest.raises(ValidationError):
        Modelo(producto_id=1, cantidad=cantidad)
