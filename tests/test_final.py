from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.analisis import cargar_demo,simular
from src.riesgo import evaluar
import numpy as np

def test_modelo():
    x,_=cargar_demo(Path(__file__).resolve().parents[1]/'data')
    r,f,v=simular(x,n=200)
    z=evaluar(x,n=200)
    assert np.allclose(v,z['vp'])
    assert z['cvar']>=z['var']
    assert (f.sum(axis=1)<=x.venta_vendible.sum()+.01).all()
    assert (simular(x,0,n=100)[2]==0).all()
    assert r.riesgo_faltante.between(0,1).all()
