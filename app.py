from flask import Flask, render_template, request
import csv

app = Flask(__name__)

DATA_FILE = 'world-data-2023-CLEAN.csv'

# Función para cargar datos del CSV como una lista de diccionarios (sin DictReader)
def load_data():
    with open(DATA_FILE, encoding='utf-8') as f:
        reader = csv.reader(f)
        headers = next(reader)  # La primera fila son los encabezados
        data = [dict(zip(headers, row)) for row in reader]
    return data

data = load_data()

VARIABLES = {
    'GDP': 'GDP',                # PIB
    'Population': 'Population',  # Población
    'Life expectancy': 'Life expectancy',  # Esperanza de vida
    'Land AreaKm2': 'Land AreaKm2'        # Superficie en km2
}

@app.route('/', methods=['GET', 'POST'])
def index():
    country_names = sorted({row['Country'] for row in data})
    selected_country = None
    country_data = None

    if request.method == 'POST':
        selected_country = request.form.get('country')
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

@app.route('/query', methods=['GET', 'POST'])
def query():
    results = None
    error = None
    variable_selected = min_value = max_value = None

    if request.method == 'POST':
        variable_selected = request.form.get('variable')
        try:
            min_value = float(request.form.get('min'))
            max_value = float(request.form.get('max'))
            if min_value > max_value:
                error = "El valor mínimo no puede ser mayor que el máximo."
            else:
                filtered = [
                    row['Country'] for row in data
                    if row.get(VARIABLES[variable_selected])
                    and min_value <= safe_float(row.get(VARIABLES[variable_selected])) <= max_value
                ]
                results = filtered
        except Exception:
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

