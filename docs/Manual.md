# Manual de usuario
1. Ejecutar según README. No usar el botón Desplegar con información privada.
2. Consulta Excel: lectura sin modificaciones. La versión pública utiliza CSV ficticios.
3. Pruebas locales: confirmar apertura, consultar existencias, registrar venta por múltiplos del lote, entrada con costo completo, salida con motivo o gasto con categoría. Confirmar una sola vez.
4. Ventas: revisar ingresos sin IVA, costo de ventas y margen bruto. No representa cobros certificados.
5. Inventario: comprobar existencias y descargar CSV. Gastos: separar históricos y adicionales.
6. Demanda, Compras y Riesgo financiero: modificar hipótesis e interpretar resultados condicionales; riesgo de faltante es demanda superior al stock, agotamiento incluye igualdad.
7. Reportes y respaldo: descargar SQLite y CSV; cerrar y reabrir la aplicación, verificar persistencia. Para restaurar una copia, detener la aplicación y sustituir únicamente la base correspondiente después de comprobar su contenido.
8. Registro real local (solo privado): no activarlo hasta conciliar físicamente existencias, costos y fecha de apertura. No sincroniza MySQL ni Excel. No es un sistema contable o fiscal completo.
