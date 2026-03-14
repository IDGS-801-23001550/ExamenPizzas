from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, RadioField, SelectMultipleField, widgets, DateField
from wtforms.validators import DataRequired, Optional
from datetime import datetime

class MultiCheckboxField(SelectMultipleField):
    widget = widgets.ListWidget(prefix_label=False)
    option_widget = widgets.CheckboxInput()

class PizzeriaForm(FlaskForm):
    nombre = StringField('Nombre', validators=[Optional()])
    direccion = StringField('Dirección', validators=[Optional()])
    telefono = StringField('Teléfono', validators=[Optional()])
    fecha = DateField('Fecha del pedido', format='%Y-%m-%d', default=datetime.now, validators=[Optional()])
    
    tamano = RadioField('Tamaño', choices=[
        ('Chica', 'Chica $40'),
        ('Mediana', 'Mediana $80'),
        ('Grande', 'Grande $120')
    ], validators=[Optional()])
    
    ingredientes = MultiCheckboxField('Ingredientes', choices=[
        ('Jamon', 'Jamón $10'),
        ('Pina', 'Piña $10'),
        ('Champiñones', 'Champiñones $10')
    ])
    
    cantidad = IntegerField('Num. Pizzas', validators=[Optional()])