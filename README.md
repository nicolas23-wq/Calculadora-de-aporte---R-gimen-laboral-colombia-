# Calculadora de Aportes - Régimen Laboral y Seguridad Social (Flask)

Repositorio con una **app Flask** que calcula los aportes de seguridad social (pensión, salud, ARL, parafiscales) en Colombia a partir del salario y parámetros configurables.

> Basado en el documento de la asignatura *Régimen Laboral y de la Seguridad Social* (Evidencia 30%). Fuente: Aplicativo_RegimenLaboral_30%.pdf. fileciteturn0file0

## Estructura del proyecto
```
/app                      # código de aplicación
  ├─ templates/           # templates Jinja2
  ├─ static/              # assets estáticos (css/js)
  ├─ models.py
  ├─ routes.py
  ├─ calculations.py
  └─ __init__.py
run.py
requirements.txt
README.md
.env.example
tests/
```

## Requisitos
- Python 3.10+
- pip

## Instalación local
1. Clonar el repositorio
2. Crear y activar un entorno virtual
3. Copiar `.env.example` a `.env` y ajustar valores si es necesario
4. Instalar dependencias:
```bash
pip install -r requirements.txt
```

5. Ejecutar la app:
```bash
python run.py
```

La app se ejecutará por defecto en `http://127.0.0.1:5000`.

## Notas legales / de fuentes
Las tasas de cotización (salud, pensión, ARL, parafiscales) pueden cambiar con el tiempo. En este repositorio las tasas están parametrizadas vía variables de entorno para actualizarlas fácilmente. Algunas referencias consultadas para la implementación y valores orientativos:
- Tarifas ARL por nivel de riesgo (ej. 0.522% - 6.96%). citeturn0search5
- Salud: 12.5% total (8.5% empleador / 4% empleado). citeturn0search0turn0search4
- Parafiscales: 9% total (Caja 4%, ICBF 3%, SENA 2%). citeturn0search2turn0search14
- Pensión: tasa combinada típica ~16% (12% empleador + 4% empleado) — revisar reforma y fuentes oficiales. citeturn0search6turn0news40

Asegúrate de actualizar las tasas con normativa vigente antes de usar en producción.
