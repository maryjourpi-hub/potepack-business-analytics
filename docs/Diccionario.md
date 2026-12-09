# Diccionario de datos
| Campo | Unidad / significado |
|---|---|
| sku | Identificador único del producto |
| producto | Descripción |
| stock | Piezas completas |
| lote | Piezas por unidad comercial |
| vendible | stock redondeado hacia abajo a múltiplos del lote |
| costo | MXN por pieza, costo asignado completo |
| precio_bruto | MXN por pieza, incluye IVA |
| precio_neto | MXN por pieza, sin IVA |
| inversion | stock × costo |
| venta_potencial | stock × precio neto, incluye piezas sueltas |
| venta_vendible | vendible × precio neto |
| margen_unitario | precio neto menos costo |
| riesgo_faltante | proporción de trayectorias con demanda superior al stock en seis meses |
| riesgo_plazo | proporción con demanda superior al stock durante entrega |
| reorden | cuantil de demanda durante plazo, en piezas |
| seguridad | diferencia no negativa entre reorden y demanda media del plazo redondeada al lote |
| movimientos | fecha, SKU, tipo, piezas, precio y costo históricos en centavos, nota |
| gastos | fecha, concepto, categoría, monto (centavos en SQLite, MXN en fuente) |
