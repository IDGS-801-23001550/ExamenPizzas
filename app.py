from flask import Flask,redirect, url_for
from flask_wtf.csrf import CSRFProtect
from flask import g
from config import DevelopmentConfig
from models import db
from flask_migrate import Migrate

from pedidos.routes import pedidos
from consultar_ventas.routes import consultar_ventas
from detalles.routes import detalles

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

app.register_blueprint(pedidos)
app.register_blueprint(consultar_ventas)
app.register_blueprint(detalles)

csrf = CSRFProtect()
migrate = Migrate(app, db)
csrf.init_app(app)
db.init_app(app)

@app.route("/")
def index():
	return redirect(url_for('pedidos.registro_pedido'))

if __name__ == '__main__':
	with app.app_context():
		db.create_all()
	app.run()