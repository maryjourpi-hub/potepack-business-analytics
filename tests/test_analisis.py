from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from analisis import cargar_demo,simular
def test_datos():
    inv,g=cargar_demo(Path(__file__).resolve().parents[1]/"data")
    assert len(inv)==6
    assert inv.stock.sum()==1466
    r,f,v=simular(inv,0,n=100)
    assert (v==0).all()
    assert r.riesgo_faltante.between(0,1).all()
