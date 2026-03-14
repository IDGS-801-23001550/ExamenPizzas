from flask import Blueprint

consultar_ventas = Blueprint(
    'consultar_ventas',
    __name__,
    template_folder = 'templates',
    static_folder = 'static')

from . import routes