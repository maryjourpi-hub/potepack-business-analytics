from pathlib import Path
import pandas as pd
import numpy as np

def cargar(ruta):
    inv = pd.read_excel(ruta, sheet_name="Inventario y Costos", header=4, usecols="A:W")
    cat = pd.read_excel(ruta, sheet_name="Catálogo Técnico", header=4)
    cat = cat[cat["SKU"].notna()].copy()
    inv = inv[inv["SKU"].isin(cat["SKU"])].copy()
    inv.columns = ["sku","producto","pedidas","cuerpos","tapas","diferencia","sobrante_cuerpos","sobrante_tapas","stock","paquetes_excel","sueltas_excel","costo_envase","gasto_excel","costo_excel","multiplicador","precio_neto_excel","iva_excel","precio_bruto","precio_paquete_excel","inversion_excel","venta_excel","utilidad_excel","bodega"]
    gastos = pd.read_excel(ruta, sheet_name="Gastos Indirectos", header=4, nrows=15)
    gastos.columns = ["fecha","concepto","categoria","monto"]
    assert inv.sku.is_unique and len(inv)==len(cat), "Revisar catálogo y SKU"
    assert (inv[["stock","pedidas","costo_envase","precio_bruto"]]>=0).all().all()
    iva = float(pd.read_excel(ruta, sheet_name="Inventario y Costos", header=None).iloc[3,16])
    reserva = float(pd.read_excel(ruta, sheet_name="Gastos Indirectos", header=None).iloc[24,3])
    inv["lote"] = np.where(inv.sku.eq("KIT"),1,10)
    inv["vendible"] = inv.stock // inv.lote * inv.lote
    inv["gasto_unitario"] = round(gastos.monto.sum()*(1+reserva)/inv.pedidas.sum(),2)
    inv["costo"] = inv.costo_envase + inv.gasto_unitario
    inv["precio_neto"] = inv.precio_bruto/(1+iva)
    inv["margen_unitario"] = inv.precio_neto-inv.costo
    inv["inversion"] = inv.stock*inv.costo
    inv["venta_potencial"] = inv.stock*inv.precio_neto
    inv["utilidad_potencial"] = inv.venta_potencial-inv.inversion
    inv["venta_vendible"] = inv.vendible*inv.precio_neto
    for a,b in [("costo","costo_excel"),("inversion","inversion_excel"),("venta_potencial","venta_excel"),("utilidad_potencial","utilidad_excel")]:
        assert np.allclose(inv[a],inv[b],atol=.02), f"Diferencia en {a}"
    return inv, gastos

def simular(inv, fraccion=.10, tasa=.12, n=5000, semilla=42, detalle=False):
    # Demanda mensual Poisson en lotes; tasa efectiva anual supuesta.
    if fraccion<0 or tasa<=-1 or n<1: raise ValueError("Parámetros inválidos")
    rng=np.random.default_rng(semilla)
    resultados=[]; flujos=np.zeros((n,6)); margen=np.zeros_like(flujos)
    for r in inv.itertuples():
        stock=int(r.vendible/r.lote)
        media=stock*fraccion
        demanda=rng.poisson(media,size=(n,6))
        acumulada=demanda.cumsum(axis=1)
        ventas=np.diff(np.minimum(acumulada,stock),axis=1,prepend=0)*r.lote
        flujos+=ventas*r.precio_neto
        margen+=ventas*(r.precio_neto-r.costo)
        plazo=rng.integers(83,127,size=n) # uniforme supuesta, no ajustada
        demanda_plazo=rng.poisson(media*plazo/30)
        reorden=int(np.quantile(demanda_plazo,.95,method="higher"))*r.lote
        resultados.append(dict(sku=r.sku, demanda_mensual=media*r.lote, ventas_esperadas=ventas.sum(axis=1).mean(), riesgo_faltante=(acumulada[:,-1]>stock).mean(), riesgo_agotamiento=(acumulada[:,-1]>=stock).mean(), reorden=reorden, seguridad=max(0,reorden-int(np.ceil(demanda_plazo.mean()))*r.lote), riesgo_plazo=(demanda_plazo>stock).mean(), alerta=r.vendible<=reorden, margen_unitario=r.margen_unitario))
    vp=(flujos/(1+tasa)**(np.arange(1,7)/12)).sum(axis=1)
    return (pd.DataFrame(resultados), flujos, vp, margen) if detalle else (pd.DataFrame(resultados), flujos, vp)

def cargar_demo(carpeta):
    """Datos totalmente sintéticos; no reutilizan registros privados."""
    inv=pd.read_csv(Path(carpeta)/'inventario_demo.csv')
    gastos=pd.read_csv(Path(carpeta)/'gastos_demo.csv')
    inv['vendible']=inv.stock//inv.lote*inv.lote
    inv['precio_neto']=inv.precio_bruto/1.16
    inv['margen_unitario']=inv.precio_neto-inv.costo
    inv['inversion']=inv.stock*inv.costo
    inv['venta_potencial']=inv.stock*inv.precio_neto
    inv['utilidad_potencial']=inv.venta_potencial-inv.inversion
    inv['venta_vendible']=inv.vendible*inv.precio_neto
    return inv,gastos
