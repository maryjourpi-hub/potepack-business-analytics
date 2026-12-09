from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.analisis import cargar_demo
from src.operaciones import iniciar,movimiento,consultar,gasto,respaldo

def test_registro(tmp_path):
    inv,_=cargar_demo(Path(__file__).resolve().parents[1]/'data')
    db=tmp_path/'test.sqlite'; iniciar(db,inv)
    p=next(x for x in consultar(db,'productos') if x['stock']>=x['lote'])
    movimiento(db,p['sku'],'Venta',p['lote'],'2026-12-08',precio=20)
    iniciar(db,inv)
    assert next(x for x in consultar(db,'productos') if x['sku']==p['sku'])['stock']==p['stock']-p['lote']
    try: movimiento(db,p['sku'],'Salida',p['stock']+1,'2026-12-08')
    except ValueError: pass
    else: assert False
    movimiento(db,p['sku'],'Entrada',p['lote'],'2026-12-08',costo=12)
    gasto(db,'2026-12-08','Prueba','General',100)
    respaldo(db,tmp_path/'copia.sqlite')
    assert len(consultar(tmp_path/'copia.sqlite','movimientos'))==2
