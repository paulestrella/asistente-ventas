from decimal import Decimal
from enum import Enum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator


class Modelo(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class EstadoPedido(str, Enum):
    PENDIENTE = "pendiente"
    CONFIRMADO = "confirmado"
    CANCELADO = "cancelado"
    COMPLETADO = "completado"


class ProductoNuevo(Modelo):
    sku: str = Field(min_length=1)
    nombre: str = Field(min_length=1)
    descripcion: str = Field(min_length=1)
    precio: Decimal = Field(ge=0, decimal_places=2, strict=True)
    stock: int = Field(ge=0, strict=True)


class Producto(ProductoNuevo):
    producto_id: int = Field(gt=0)


class LineaPedidoSolicitada(Modelo):
    producto_id: int = Field(gt=0)
    cantidad: int = Field(ge=1, le=50, strict=True)


class PedidoSolicitado(Modelo):
    lineas: list[LineaPedidoSolicitada] = Field(min_length=1)

    @model_validator(mode="after")
    def rechazar_productos_repetidos(self) -> Self:
        producto_ids = [linea.producto_id for linea in self.lineas]
        if len(producto_ids) != len(set(producto_ids)):
            raise ValueError("un producto solo puede aparecer una vez por pedido")
        return self


class LineaPedido(LineaPedidoSolicitada):
    pedido_item_id: int = Field(gt=0)
    precio_unitario: Decimal = Field(ge=0, decimal_places=2, strict=True)

    @computed_field
    @property
    def subtotal(self) -> Decimal:
        return self.precio_unitario * self.cantidad


class Pedido(Modelo):
    pedido_id: int = Field(gt=0)
    cliente_id: str = Field(min_length=1)
    estado: EstadoPedido = EstadoPedido.PENDIENTE
    lineas: list[LineaPedido] = Field(min_length=1)

    @model_validator(mode="after")
    def rechazar_productos_repetidos(self) -> Self:
        producto_ids = [linea.producto_id for linea in self.lineas]
        if len(producto_ids) != len(set(producto_ids)):
            raise ValueError("un producto solo puede aparecer una vez por pedido")
        return self

    @computed_field
    @property
    def total(self) -> Decimal:
        return sum(
            (linea.subtotal for linea in self.lineas),
            start=Decimal("0.00"),
        )
