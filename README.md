# PotePack | Business Analytics V5.0

Sistema local de gestión de inventarios y análisis financiero-actuarial para un negocio de envases. Integra Python, Pandas, NumPy, Plotly, Streamlit y SQLite.

## Inicio rápido (Windows / VS Code)
Desde la carpeta que contiene `requirements.txt`:
```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1
```
Si actualizas una instalación existente, no recrees `.venv`. Detén Streamlit y copia exclusivamente las carpetas/archivos del ZIP de actualización a la raíz. No reemplaces `data`. Abre http://127.0.0.1:8501. Ctrl+C detiene el servidor.

## Organización
- `dashboard/`: aplicación y marca visual.
- `src/`: validación, simulación, riesgo, operaciones SQLite y exportación de resultados.
- `data/`: fuente de datos (privada o sintética según distribución).
- `docs/`: documento académico, manual, diccionario de datos.
- `tests/`: pruebas automatizadas.
- `results/`: resultados reproducibles. `python -m src.generar_resultados`.
- `PotePack_Analytics.ipynb`: notebook reproducible de análisis.
- `sql/` (solo privado): antecedente MySQL, no conectado; no ejecutar sobre producción.

## Modelos
Demanda Poisson en lotes con media proporcional al stock vendible inicial. Ventas limitadas al stock, sin reposición en seis meses. VP con tasa efectiva anual; VaR y CVaR de la brecha capital menos VP. Reorden por cuantil del 95% de demanda durante plazo uniforme supuesto de 83–126 días. No son pronósticos calibrados. Recuperación nominal y descontada no equivalen a utilidad neta. Los gastos nuevos no se capitalizan automáticamente.

## Pruebas
`python -m pip install pytest` y `python -m pytest -q`. Para ejecutar la aplicación no se requiere pytest. El servidor debe permanecer local. Pruebas locales y registro real son archivos SQLite independientes; el Excel no se modifica. Sin sincronización MySQL, facturación, cancelación ni sistema multiusuario. Verificar apertura y respaldar antes de uso real.

## Privacidad
La distribución privada no se publica. La distribución pública contiene exclusivamente registros sintéticos y no permite el modo real. Los archivos descargados desde una instalación privada también son confidenciales. Revisar archivos y metadatos antes de publicar.
