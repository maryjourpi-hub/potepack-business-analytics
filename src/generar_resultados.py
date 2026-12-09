"""Genera resultados reproducibles desde la raíz: python -m src.generar_resultados."""
from pathlib import Path
import pandas as pd
from src.analisis import cargar,cargar_demo
from src.riesgo import evaluar
ROOT=Path(__file__).resolve().parents[1]
def main():
    demo=(ROOT/'data/inventario_demo.csv').exists()
    x,g=cargar_demo(ROOT/'data') if demo else cargar(ROOT/'data/inventario_privado.xlsx')
    out=ROOT/'results'; out.mkdir(exist_ok=True)
    rows=[]
    for f in [.05,.1,.2]:
        z=evaluar(x,f)
        rows.append(dict(demanda=f,vp=z['vp'].mean(),var=z['var'],cvar=z['cvar'],recuperacion=z['recuperacion'][-1],recuperacion_vp=z['recuperacion_vp'][-1]))
        z['riesgo'].to_csv(out/f'riesgo_{int(f*100)}.csv',index=False)
    pd.DataFrame(rows).to_csv(out/'escenarios.csv',index=False)
    print(pd.DataFrame(rows).to_string(index=False))
if __name__=='__main__': main()
