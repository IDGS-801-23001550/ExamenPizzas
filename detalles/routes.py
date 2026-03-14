from flask import render_template
from . import detalles
from models import db, Pedidos, DetallePedidos, Clientes, Pizzas

@detalles.route("/ventas/detalle/<int:id_pedido>", methods=["GET"])
def ver_detalle(id_pedido):
    pedido = Pedidos.query.get_or_404(id_pedido)
    
    cliente = Clientes.query.get_or_404(pedido.id_cliente)
    
    items = db.session.query(DetallePedidos, Pizzas)\
                      .join(Pizzas, DetallePedidos.id_pizza == Pizzas.id_pizza)\
                      .filter(DetallePedidos.id_pedido == id_pedido)\
                      .all()
    
    return render_template("detalles/detalles_ventas.html", 
                           pedido=pedido, 
                           cliente=cliente, 
                           items=items)