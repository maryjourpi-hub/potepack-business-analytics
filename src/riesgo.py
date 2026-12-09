"""Modelo común de flujos, recuperación y riesgo de capital."""
import numpy as np
from src.analisis import simular

def evaluar(inv, fraccion=.10, tasa=.12, n=5000, semilla=42):
    riesgo,cobros,vp,margen=simular(inv,fraccion,tasa,n,semilla,detalle=True)
    capital=float(inv.inversion.sum())
    brecha=capital-vp
    var=float(np.quantile(brecha,.95))
    cvar=float(np.sort(brecha)[-max(1,int(np.ceil(.05*n))):].mean())
    recuperacion=(cobros.cumsum(axis=1)>=capital).mean(axis=0)
    recuperacion_vp=(np.cumsum(cobros/(1+tasa)**(np.arange(1,7)/12),axis=1)>=capital).mean(axis=0)
    return dict(vp=vp,brecha=brecha,var=var,cvar=cvar,capital=capital,recuperacion=recuperacion,recuperacion_vp=recuperacion_vp,margen=margen.sum(axis=1),cobros=cobros,riesgo=riesgo)
