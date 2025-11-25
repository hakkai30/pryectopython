from flask import Flask, render_template, request
import csv

app = Flask(__name__)

DATA_FILE = 'world-data-2023-CLEAN.csv'  # Nombre del archivo CSV con los datos

# Función para cargar datos del CSV como una lista de diccionarios
def load_data():
    with open(DATA_FILE, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        data = [row for row in reader]
    return data

data = load_data()  # Cargamos globalmente los datos

# Variables disponibles para filtrar en la segunda página
VARIABLES = {
    'GDP': 'GDP',  # PIB
    'Population': 'Population',  # Población
    'Life expectancy': 'Life expectancy',  # Esperanza de vida
    'Land AreaKm2': 'Land AreaKm2'  # Superficie en km2
}

# Ruta de la página principal
@app.route('/', methods=['GET', 'POST'])
def index():
    country_names = sorted({row['Country'] for row in data})  # Lista ordenada de países
    selected_country = None
    country_data = None

    if request.method == 'POST':
        # Recogemos país seleccionado del formulario
        selected_country = request.form.get('country')
        # Buscamos los datos del país seleccionado
        for row in data:
            if row['Country'] == selected_country:
                country_data = row
                break

    return render_template(
        'index.html',
        countries=country_names,
        selected_country=selected_country,
        country_data=country_data
    )

# Ruta para la página de consulta por variable y rango
@app.route('/query', methods=['GET', 'POST'])
def query():
    results = None
    error = None
    variable_selected = min_value = max_value = None

    if request.method == 'POST':
        # Recogemos la variable y los valores del rango del formulario
        variable_selected = request.form.get('variable')
        try:
            min_value = float(request.form.get('min'))
            max_value = float(request.form.get('max'))
            if min_value > max_value:
                error = "El valor mínimo no puede ser mayor que el máximo."
            else:
                # Filtramos países cuyos valores estén dentro del rango indicado
                filtered = [
                    row['Country'] for row in data
                    if row[VARIABLES[variable_selected]]
                    and min_value <= safe_float(row[VARIABLES[variable_selected]]) <= max_value
                ]
                results = filtered
        except Exception:
            # Si ocurre algún problema (por ejemplo, valores vacíos o no numéricos)
            error = "Introduce valores numéricos válidos."

    return render_template(
        'query.html',
        variables=list(VARIABLES.keys()),
        variable_selected=variable_selected,
        min_value=min_value,
        max_value=max_value,
        results=results,
        error=error
    )

# Función auxiliar para convertir a float o NaN si no es válido
def safe_float(val):
    try:
        return float(val)
    except (ValueError, TypeError):
        return float('nan')

if __name__ == '__main__':
    app.run(debug=True)
