"""Registro local persistente, separado del Excel y del SQL histórico."""
import sqlite3
from contextlib import contextmanager
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

def centavos(x):
    return int((Decimal(str(x))*100).quantize(Decimal('1'), rounding=ROUND_HALF_UP))

@contextmanager
def conexion(ruta):
    c=sqlite3.connect(ruta, timeout=15)
    c.row_factory=sqlite3.Row
    c.execute('PRAGMA foreign_keys=ON')
    try:
        with c: yield c
    finally: c.close()

def iniciar(ruta, inv):
    with conexion(ruta) as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS productos(sku TEXT PRIMARY KEY, stock INTEGER NOT NULL CHECK(stock>=0), lote INTEGER NOT NULL CHECK(lote>0), costo INTEGER NOT NULL, precio INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS movimientos(id INTEGER PRIMARY KEY, fecha TEXT NOT NULL, sku TEXT NOT NULL REFERENCES productos(sku), tipo TEXT NOT NULL, piezas INTEGER NOT NULL CHECK(piezas>0), precio INTEGER NOT NULL, costo INTEGER NOT NULL, nota TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS gastos(id INTEGER PRIMARY KEY, fecha TEXT NOT NULL, concepto TEXT NOT NULL, categoria TEXT NOT NULL, monto INTEGER NOT NULL CHECK(monto>0));''')
        c.execute('BEGIN IMMEDIATE')
        existentes=c.execute('SELECT COUNT(*) FROM productos').fetchone()[0]
        if not existentes:
            c.executemany('INSERT INTO productos VALUES(?,?,?,?,?)',[(str(r.sku),int(r.stock),int(r.lote),centavos(r.costo),centavos(r.precio_bruto)) for r in inv.itertuples()])
        elif {r[0] for r in c.execute('SELECT sku FROM productos')} != set(inv.sku.astype(str)):
            raise ValueError('El catálogo no coincide con la base local.')

def movimiento(ruta, sku, tipo, piezas, fecha, nota='', precio=None, costo=None):
    date.fromisoformat(str(fecha))
    if tipo not in ('Venta','Entrada','Salida') or int(piezas)!=piezas or piezas<=0: raise ValueError('Movimiento inválido')
    with conexion(ruta) as c:
        c.execute('BEGIN IMMEDIATE')
        p=c.execute('SELECT * FROM productos WHERE sku=?',(sku,)).fetchone()
        if p is None: raise ValueError('SKU desconocido')
        if tipo=='Venta' and piezas%p['lote']: raise ValueError('La venta debe respetar el lote.')
        nuevo=p['stock']+piezas*(1 if tipo=='Entrada' else -1)
        if nuevo<0: raise ValueError('Existencias insuficientes.')
        pr=centavos(precio) if precio is not None else p['precio']
        co=p['costo']
        if tipo=='Entrada':
            if costo is None or costo<0: raise ValueError('Indica el costo completo de entrada.')
            co=centavos(costo)
            promedio=round((p['stock']*p['costo']+piezas*co)/nuevo)
        else: promedio=co
        if pr<0: raise ValueError('Precio inválido')
        c.execute('UPDATE productos SET stock=?, costo=? WHERE sku=?',(nuevo,promedio,sku))
        c.execute('INSERT INTO movimientos(fecha,sku,tipo,piezas,precio,costo,nota) VALUES(?,?,?,?,?,?,?)',(str(fecha),sku,tipo,piezas,pr,co,nota))

def gasto(ruta, fecha, concepto, categoria, monto):
    date.fromisoformat(str(fecha))
    if not concepto.strip() or not categoria.strip() or centavos(monto)<=0: raise ValueError('Completa los datos del gasto.')
    with conexion(ruta) as c: c.execute('INSERT INTO gastos(fecha,concepto,categoria,monto) VALUES(?,?,?,?)',(str(fecha),concepto,categoria,centavos(monto)))

def consultar(ruta, tabla):
    if tabla not in ('productos','movimientos','gastos'): raise ValueError('Tabla inválida')
    with conexion(ruta) as c: return [dict(r) for r in c.execute('SELECT * FROM '+tabla)]

def respaldo(ruta, destino):
    with conexion(ruta) as origen, conexion(destino) as copia: origen.backup(copia)
