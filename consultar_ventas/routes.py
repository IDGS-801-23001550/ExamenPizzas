from flask import render_template, request
from . import consultar_ventas
from models import Pedidos
from sqlalchemy import extract
import calendar
import unicodedata

def normalizar(texto):
    """Elimina acentos y convierte a minúsculas."""
    nfkd_form = unicodedata.normalize('NFKD', texto)
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)]).lower()

@consultar_ventas.route("/ventas/consultar", methods=["GET", "POST"])
def consultar():
    ventas = []
    total_general = 0
    
    if request.method == "POST":
        tipo = request.form.get("tipo")
        valor_bruto = request.form.get("busqueda", "").strip()
        valor = normalizar(valor_bruto)

        if tipo == "mes":
            meses_es = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", 
                        "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
            
            meses_map = {normalizar(m): i for i, m in enumerate(meses_es) if m}
            
            if valor in meses_map:
                num_mes = meses_map[valor]
                ventas = Pedidos.query.filter(extract('month', Pedidos.fecha) == num_mes).all()
        
        elif tipo == "dia":
            dias_map = {
                "lunes": 0, "martes": 1, "miercoles": 2, 
                "jueves": 3, "viernes": 4, "sabado": 5, "domingo": 6
            }
            if valor in dias_map:
                dia_idx = dias_map[valor]
                todos = Pedidos.query.all()
                ventas = [p for p in todos if p.fecha and p.fecha.weekday() == dia_idx]
            
        total_general = sum(float(v.total) for v in ventas)
        
    return render_template("consultar_ventas/mostrar_ventas.html", 
                           ventas=ventas, 
                           total_general=total_general)