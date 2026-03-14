from flask import render_template, request, redirect, url_for, session, flash
from forms import PizzeriaForm
from sqlalchemy import func
from . import pedidos
from models import db, Clientes, Pedidos, DetallePedidos, Pizzas
import forms
from datetime import datetime

@pedidos.route("/pizzeria", methods=["GET", "POST"])
def registro_pedido():
    form = PizzeriaForm(request.form)
    
    if 'carrito' not in session: session['carrito'] = []
    if 'cliente_data' not in session: session['cliente_data'] = {}

    precios_tam = {'Chica': 40, 'Mediana': 80, 'Grande': 120}

    if request.method == 'POST':
        session['cliente_data'] = {
            'nombre': form.nombre.data,
            'direccion': form.direccion.data,
            'telefono': form.telefono.data,
            'fecha': str(form.fecha.data) if form.fecha.data else datetime.now().strftime('%Y-%m-%d')
        }
        session.modified = True

        if "btn_agregar" in request.form:
            if form.tamano.data and form.cantidad.data:
                ingredientes_data = form.ingredientes.data or []
                sub_total = (precios_tam[form.tamano.data] + (len(ingredientes_data) * 10)) * form.cantidad.data
                
                session['carrito'].append({
                    'tamano': form.tamano.data, 
                    'ingredientes': ",".join(ingredientes_data),
                    'cantidad': form.cantidad.data, 
                    'subtotal': float(sub_total)
                })
                session.modified = True
            else:
                flash("Para agregar, selecciona al menos el tamaño y la cantidad.")
            return redirect(url_for('pedidos.registro_pedido'))

        elif "btn_quitar" in request.form:
            indices_seleccionados = request.form.getlist('indices_quitar')
            indices_a_eliminar = sorted([int(i) for i in indices_seleccionados], reverse=True)
            for index in indices_a_eliminar:
                if 0 <= index < len(session['carrito']):
                    session['carrito'].pop(index)
            session.modified = True
            return redirect(url_for('pedidos.registro_pedido'))

        elif "btn_terminar" in request.form:
            c = session['cliente_data']
            if not c['nombre'] or not c['direccion'] or not c['telefono']:
                flash("Error: Debes llenar todos los datos del cliente antes de terminar.")
            elif not session['carrito']:
                flash("Error: El carrito está vacío.")
            else:
                cliente = Clientes(nombre=c['nombre'], direccion=c['direccion'], telefono=c['telefono'])
                db.session.add(cliente)
                db.session.flush() 
                
                total_pedido = sum(i['subtotal'] for i in session['carrito'])
                pedido = Pedidos(id_cliente=cliente.id_cliente, fecha=datetime.strptime(c['fecha'], '%Y-%m-%d'), total=total_pedido)
                db.session.add(pedido)
                db.session.flush()
                
                for item in session['carrito']:
                    nueva_pizza = Pizzas(tamano=item['tamano'], ingredientes=item['ingredientes'])
                    db.session.add(nueva_pizza)
                    db.session.flush() 
                    
                    detalle = DetallePedidos(id_pedido=pedido.id_pedido, id_pizza=nueva_pizza.id_pizza, 
                                            cantidad=item['cantidad'], subtotal=item['subtotal'])
                    db.session.add(detalle)
                
                db.session.commit()
                flash("¡Pedido registrado exitosamente!")
                session.pop('carrito', None)
                session.pop('cliente_data', None)
            
            return redirect(url_for('pedidos.registro_pedido'))

    if request.method == 'GET':
        c = session.get('cliente_data', {})
        form.nombre.data = c.get('nombre', '')
        form.direccion.data = c.get('direccion', '')
        form.telefono.data = c.get('telefono', '')
        try:
            form.fecha.data = datetime.strptime(c.get('fecha', ''), '%Y-%m-%d')
        except:
            form.fecha.data = datetime.now()

    fecha_hoy_str = datetime.now().strftime('%Y-%m-%d')
    ventas_total = db.session.query(func.sum(Pedidos.total)).filter(func.date(Pedidos.fecha) == fecha_hoy_str).scalar() or 0
    pedidos_hoy = db.session.query(Pedidos, Clientes).join(Clientes, Pedidos.id_cliente == Clientes.id_cliente).filter(Pedidos.fecha == fecha_hoy_str).all()
            
    return render_template("pedidos/pedidos.html", form=form, carrito=session['carrito'], ventas_total=ventas_total, pedidos_hoy=pedidos_hoy)