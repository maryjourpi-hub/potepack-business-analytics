"""Interfaz privada con registro local opcional."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
from datetime import date
import tempfile
from src.operaciones import iniciar, movimiento, gasto, consultar, respaldo
import pandas as pd
import numpy as np
import plotly.express as px
from src.analisis import cargar, simular, cargar_demo
from src.riesgo import evaluar

st.set_page_config(page_title='PotePack | Business Analytics', page_icon='📦', layout='wide')
ROOT = Path(__file__).resolve().parents[1]
logo = ROOT / 'dashboard' / 'assets' / 'logo.png'
if logo.exists():
    st.sidebar.image(str(logo), width=150)
st.markdown("""<style>
.block-container {max-width: 1450px; padding-top: 2.5rem;}
[data-testid="stMetric"] {border: 1px solid #DCE1D8; border-radius: 10px; padding: 16px; background: #FFFFFF;}
[data-testid="stSidebar"] {border-right: 1px solid #DCE1D8;}
h1,h2,h3 {letter-spacing: -0.025em;}
</style>""", unsafe_allow_html=True)
px.defaults.color_discrete_sequence = ['#3D4935','#84917C','#B7BFB0','#555555','#DCE1D8']
st.title('PotePack | Analítica empresarial')
st.caption('V5.0 · Panel de administración')
st.caption('Inteligencia empresarial · Inventario, finanzas y riesgo')
@st.cache_data
def leer(archivo):
    return cargar(archivo)
@st.cache_data
def escenarios(inv, fraccion, tasa, n):
    return simular(inv,fraccion,tasa,n)
def mx(v): return f'${v:,.2f} MXN'
def tabla(df,nombre):
    st.dataframe(df,hide_index=True,width='stretch')
    st.download_button('Descargar CSV',df.to_csv(index=False).encode('utf-8-sig'),nombre,mime='text/csv',key=nombre)
demo=(ROOT/'data'/'inventario_demo.csv').exists()
archivo=None if demo else st.sidebar.file_uploader('Excel maestro privado',type=['xlsx'])
ruta=Path(__file__).resolve().parents[1]/'data'/'inventario_privado.xlsx'
if not demo and archivo is None and not ruta.exists():
    st.info('Sube el Excel maestro para comenzar.'); st.stop()
try:
    inv,gastos=cargar_demo(ROOT/'data') if demo else leer(archivo if archivo is not None else ruta)
except Exception as e:
    st.error(f'No se pudo validar el archivo: {e}'); st.stop()
st.sidebar.caption('Datos completamente ficticios' if demo else 'Información privada. No desplegar en internet.')
modo=st.sidebar.radio('Modo de trabajo',['Consulta Excel','Pruebas locales'] if demo else ['Consulta Excel','Pruebas locales','Registro real local'])
base=Path(__file__).resolve().parents[1]/'data'/('pruebas_privado.sqlite' if modo=='Pruebas locales' else 'operaciones_privado.sqlite')
if modo!='Consulta Excel':
    if archivo is not None:
        st.error('Para registrar operaciones utiliza el Excel incluido, no una carga alternativa.'); st.stop()
    if not base.exists():
        st.warning('Inicializará existencias a partir del Excel incluido. Verifica que correspondan a la fecha de apertura.')
        if not st.button('Confirmar inventario inicial'): st.stop()
    iniciar(base,inv)
    local=pd.DataFrame(consultar(base,'productos')).set_index('sku')
    inv=inv.copy()
    inv['stock']=inv.sku.map(local.stock)
    inv['costo']=inv.sku.map(local.costo)/100
    inv['vendible']=inv.stock//inv.lote*inv.lote
    inv['margen_unitario']=inv.precio_neto-inv.costo
    inv['inversion']=inv.stock*inv.costo
    inv['venta_potencial']=inv.stock*inv.precio_neto
    inv['utilidad_potencial']=inv.venta_potencial-inv.inversion
    inv['venta_vendible']=inv.vendible*inv.precio_neto
    st.warning(('DEMOSTRACIÓN · ' if demo else '')+'Modo '+modo+' · Registros separados del Excel. No sincronizado con MySQL.')
pagina=st.sidebar.radio('Navegación',['Inicio','Inventario','Ventas','Finanzas','Gastos','Demanda','Compras','Riesgo financiero','Operaciones','Reportes y respaldo','Acerca del sistema'])
if pagina=='Inicio':
    st.header('Resumen ejecutivo')
    a,b,c=st.columns(3); a.metric('Productos',len(inv)); b.metric('Piezas completas',f'{inv.stock.sum():,.0f}'); c.metric('Piezas vendibles',f'{inv.vendible.sum():,.0f}')
    a,b,c=st.columns(3); a.metric('Valor del inventario',mx(inv.inversion.sum())); b.metric('Venta potencial sin IVA',mx(inv.venta_potencial.sum())); c.metric('Utilidad bruta potencial',mx(inv.utilidad_potencial.sum()))
    st.caption('Potencial sobre todas las piezas completas, incluidas las sueltas; no son ventas realizadas.')
    st.plotly_chart(px.bar(inv.sort_values('inversion',ascending=False),x='sku',y='inversion',title='Capital en inventario por SKU'),width='stretch')
    st.warning(f'{(inv.margen_unitario<0).sum()} productos tienen margen unitario negativo.')
elif pagina=='Inventario':
    st.header('Consulta de existencias')
    q=st.text_input('Buscar producto o SKU'); d=inv[inv.sku.astype(str).str.contains(q,case=False,regex=False)|inv.producto.astype(str).str.contains(q,case=False,regex=False)].copy()
    d['sueltas']=d.stock-d.vendible
    tabla(d[['sku','producto','stock','vendible','sueltas','lote','bodega']],'inventario.csv')
    st.plotly_chart(px.bar(d,x='sku',y=['vendible','sueltas'],title='Existencias comercializables y sueltas'),width='stretch')
elif pagina=='Ventas':
    st.header('Ventas registradas')
    if modo=='Consulta Excel':
        st.info('Selecciona un modo local para consultar ventas registradas.'); st.stop()
    m=pd.DataFrame(consultar(base,'movimientos'))
    if m.empty or not (m.tipo=='Venta').any():
        st.info('Todavía no hay ventas registradas en este modo.'); st.stop()
    v=m[m.tipo=='Venta'].copy()
    v['ingreso_neto']=v.piezas*v.precio/100/1.16
    v['costo_venta']=v.piezas*v.costo/100
    v['margen_bruto']=v.ingreso_neto-v.costo_venta
    a,b,c=st.columns(3); a.metric('Ingresos sin IVA',mx(v.ingreso_neto.sum())); b.metric('Costo de ventas',mx(v.costo_venta.sum())); c.metric('Margen bruto',mx(v.margen_bruto.sum()))
    st.plotly_chart(px.bar(v.groupby('sku',as_index=False).ingreso_neto.sum(),x='sku',y='ingreso_neto'),width='stretch')
    tabla(v[['fecha','sku','piezas','ingreso_neto','costo_venta','margen_bruto','nota']],'ventas.csv')
    st.caption('Margen bruto, no utilidad neta. No implica cobro efectivo ni facturación.')
elif pagina=='Finanzas':
    st.header('Rentabilidad por producto')
    d=inv.copy(); d['margen_pct']=100*d.margen_unitario/d.precio_neto.replace(0,np.nan)
    d['precio_equilibrio_con_iva']=d.costo*(d.precio_bruto/d.precio_neto.replace(0,np.nan))
    st.plotly_chart(px.bar(d,x='sku',y='margen_unitario',color=d.margen_unitario<0,title='Margen bruto unitario sin IVA'),width='stretch')
    tabla(d[['sku','producto','costo','precio_neto','margen_unitario','margen_pct','precio_equilibrio_con_iva','utilidad_potencial']],'finanzas.csv')
    st.caption('Precio de equilibrio: cubre el costo asignado, no garantiza utilidad neta.')
elif pagina=='Gastos':
    st.header('Gastos indirectos'); st.metric('Total registrado',mx(gastos.monto.sum()))
    st.plotly_chart(px.bar(gastos.groupby('categoria',dropna=False).monto.sum().reset_index(),x='categoria',y='monto'),width='stretch')
    st.warning(f'Registros sin fecha: {gastos.fecha.isna().sum()}. No se imputan fechas.')
    tabla(gastos,'gastos.csv')
    if modo!='Consulta Excel':
        nuevos=pd.DataFrame(consultar(base,'gastos'))
        st.subheader('Gastos locales adicionales')
        if not nuevos.empty:
            nuevos['monto_mxn']=nuevos.pop('monto')/100
            st.metric('Total adicional',mx(nuevos.monto_mxn.sum())); tabla(nuevos,'gastos_locales.csv')
        else: st.info('Sin gastos adicionales registrados.')
elif pagina in ('Demanda','Compras'):
    st.header('Simulación de demanda' if pagina=='Demanda' else 'Planificación de compras')
    st.info('Escenarios hipotéticos, no pronósticos calibrados. Sin reposiciones durante seis meses.')
    fraccion=st.slider('Demanda mensual (% del inventario vendible inicial)',0,40,10)/100
    tasa=st.slider('Tasa efectiva anual de descuento (%)',0,50,12)/100
    n=st.select_slider('Trayectorias Monte Carlo',options=[1000,5000,10000],value=5000)
    riesgo,flujos,vp=escenarios(inv,fraccion,tasa,n)
    if pagina=='Demanda':
        a,b=st.columns(2); a.metric('Valor presente esperado',mx(vp.mean())); b.metric('Cobros esperados sin IVA',mx(flujos.sum(axis=1).mean()))
        df=pd.DataFrame({'Mes':range(1,7),'Esperado':flujos.mean(axis=0),'P5':np.quantile(flujos,.05,axis=0),'P95':np.quantile(flujos,.95,axis=0)})
        st.plotly_chart(px.line(df,x='Mes',y=['Esperado','P5','P95'],markers=True,title='Cobros mensuales simulados'),width='stretch')
        tabla(riesgo[['sku','demanda_mensual','ventas_esperadas','riesgo_faltante','riesgo_agotamiento']],'demanda.csv')
    else:
        d=inv[['sku','producto','vendible']].merge(riesgo,on='sku'); d['brecha_reorden']=d.vendible-d.reorden
        st.metric('SKU en umbral de revisión',int(d.alerta.sum()))
        st.plotly_chart(px.bar(d,x='sku',y=['vendible','reorden'],barmode='group',title='Inventario vendible frente al punto de reorden'),width='stretch')
        tabla(d[['sku','producto','vendible','reorden','seguridad','brecha_reorden','alerta','riesgo_plazo','riesgo_faltante']],'compras.csv')
        st.caption('Plazo uniforme supuesto de 83–126 días; cuantil 95%. No considera órdenes en tránsito. Revisar antes de comprar.')

elif pagina=='Riesgo financiero':
    st.header('Riesgo financiero y recuperación de capital')
    st.info('Escenarios hipotéticos: demanda Poisson proporcional al inventario actual, sin reposiciones, cobro inmediato y sin gastos futuros. No son pronósticos.')
    fr=st.slider('Demanda mensual supuesta (%)',0,40,10)/100
    ti=st.slider('Tasa efectiva anual (%)',0,50,12)/100
    res=evaluar(inv,fr,ti)
    a,b,c=st.columns(3)
    a.metric('VP esperado de cobros',mx(res['vp'].mean()))
    b.metric('VaR 95% de brecha de capital',mx(res['var']))
    c.metric('CVaR 95% de brecha de capital',mx(res['cvar']))
    st.caption('Brecha = costo del inventario actual menos VP de cobros. Un valor negativo indica excedente, no pérdida. No equivale a utilidad neta.')
    st.metric('Probabilidad de recuperar capital nominal en 6 meses',f"{res['recuperacion'][-1]:.1%}")
    st.metric('Probabilidad de recuperación descontada en 6 meses',f"{res['recuperacion_vp'][-1]:.1%}")
    st.metric('Margen bruto esperado de ventas',mx(res['margen'].mean()))
    st.plotly_chart(px.histogram(x=res['brecha'],nbins=40,labels={'x':'Brecha de capital (MXN)'},title='Distribución simulada de la brecha'),width='stretch')
    rec=pd.DataFrame({'Mes':range(1,7),'Nominal (%)':100*res['recuperacion'],'Descontada (%)':100*res['recuperacion_vp']})
    st.plotly_chart(px.line(rec,x='Mes',y=['Nominal (%)','Descontada (%)'],markers=True),width='stretch')
    filas=[]
    for f in [.05,.10,.20,.30]:
        for t in [0,.12,.24]:
            r=evaluar(inv,f,t)
            filas.append({'Demanda mensual (%)':100*f,'Tasa anual (%)':100*t,'VP esperado':r['vp'].mean(),'CVaR brecha':r['cvar'],'Recuperación nominal (%)':100*r['recuperacion'][-1]})
    st.subheader('Análisis de sensibilidad')
    tabla(pd.DataFrame(filas),'sensibilidad_privado.csv')

elif pagina=='Operaciones':
    st.header('Registro de operaciones')
    if modo=='Consulta Excel': st.info('Selecciona Pruebas locales en el menú para practicar.'); st.stop()
    tipo=st.radio('Tipo de operación',['Venta','Entrada','Salida','Gasto'])
    sku=st.selectbox('SKU',inv.sku.tolist()) if tipo!='Gasto' else None
    producto=inv.loc[inv.sku==sku].iloc[0] if sku is not None else None
    with st.form('registro'):
        fecha=st.date_input('Fecha',value=date.today(),max_value=date.today())
        if tipo=='Gasto':
            concepto=st.text_input('Concepto'); categoria=st.text_input('Categoría'); monto=st.number_input('Monto MXN',min_value=0.0,step=1.0)
        else:
            piezas=st.number_input('Piezas (no paquetes)',min_value=1,step=1)
            nota=st.text_input('Referencia o motivo')
            precio=st.number_input('Precio unitario con IVA',min_value=0.0,step=0.01,value=float(producto.precio_bruto),key='precio_'+str(sku)) if tipo=='Venta' else None
            costo=st.number_input('Costo completo unitario de entrada',min_value=0.0,step=0.01,value=float(producto.costo),key='costo_'+str(sku)) if tipo=='Entrada' else None
        confirmar=st.checkbox('Confirmo los datos y el modo seleccionado')
        enviar=st.form_submit_button('Guardar operación')
    if enviar:
        try:
            if not confirmar: raise ValueError('Confirma los datos primero.')
            if tipo=='Gasto': gasto(base,fecha,concepto,categoria,monto)
            else: movimiento(base,sku,tipo,piezas,fecha,nota,precio,costo)
            st.success('Operación guardada. Cambia de sección para actualizar indicadores.')
        except Exception as e: st.error(str(e))
elif pagina=='Reportes y respaldo':
    st.header('Historial y respaldo')
    if modo=='Consulta Excel': st.info('Selecciona un modo local para consultar operaciones.'); st.stop()
    m=pd.DataFrame(consultar(base,'movimientos')); g=pd.DataFrame(consultar(base,'gastos'))
    if not m.empty:
        m['precio_unitario_con_iva']=m.pop('precio')/100; m['costo_unitario']=m.pop('costo')/100
        ventas=m[m.tipo=='Venta']; st.metric('Ventas registradas con IVA',mx((ventas.piezas*ventas.precio_unitario_con_iva).sum()))
    if not g.empty: g['monto_mxn']=g.pop('monto')/100
    st.subheader('Movimientos'); tabla(m,'movimientos_privado.csv')
    st.subheader('Gastos nuevos (no incluidos en costeo histórico)'); tabla(g,'gastos_nuevos_privado.csv')
    with tempfile.TemporaryDirectory() as tmp:
        copia=Path(tmp)/'respaldo.sqlite'; respaldo(base,copia); datos=copia.read_bytes()
    st.download_button('Descargar respaldo de base local',datos,base.name,mime='application/octet-stream')

elif pagina=='Acerca del sistema':
    st.header('Acerca de PotePack V5.0')
    st.write('Sistema de gestión empresarial y análisis actuarial de inventarios, finanzas y riesgo.')
    st.write('Los escenarios Monte Carlo son hipotéticos: no constituyen pronósticos calibrados con ventas históricas.')
    st.write('Tasa mensual equivalente: (1+i)^(1/12)-1. Valor futuro equivalente al mes 6: VP*(1+i)^(6/12).')
    st.write('Las operaciones locales se guardan separadas del Excel maestro y no se sincronizan con MySQL.')
