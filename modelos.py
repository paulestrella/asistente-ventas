from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, computed_field


class Modelo(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    producto_id: int = Field(gt=0)
    cantidad: int = Field(ge=1, le=50)


class ProductoNuevo(Modelo):
    sku: str = Field(min_length=1)
    nombre: str = Field(min_length=1)
    descripcion: str = Field(min_length=1)
    precio: Decimal = Field(ge=0, decimal_places=2, strict=True)
    stock: int = Field(ge=0, strict=True)


class Producto(ProductoNuevo):
    pass


class LineaPedidoSolicitada(Modelo):
    sku: str = Field(min_length=1)
    cantidad: int = Field(ge=1, le=50, strict=True)


class PedidoSolicitado(Modelo):
    lineas: list[LineaPedidoSolicitada] = Field(min_length=1)


class LineaPedido(LineaPedidoSolicitada):
    precio_unitario: Decimal = Field(ge=0, decimal_places=2, strict=True)

    @computed_field
    @property
    def subtotal(self) -> Decimal:
        return self.precio_unitario * self.cantidad


class Pedido(Modelo):
    cliente_id: str = Field(min_length=1)
    lineas: list[LineaPedido] = Field(min_length=1)

    @computed_field
    @property
    def total(self) -> Decimal:
        return sum(
            (linea.subtotal for linea in self.lineas),
            start=Decimal("0.00"),
        )
