from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from .models import Employee
from . import db
from .calculations import calculate_contributions

main_bp = Blueprint('main', __name__)

@main_bp.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        salary = request.form.get('salary', '').strip()
        arl_rate = request.form.get('arl_rate', '').strip() or None
        try:
            salary_val = float(salary)
            arl_val = float(arl_rate) if arl_rate is not None else None
        except ValueError:
            flash('Salario o ARL inválido', 'danger')
            return redirect(url_for('main.index'))

        emp = Employee(name=name, salary=salary_val)
        db.session.add(emp)
        db.session.commit()

        result = calculate_contributions(salary_val, arl_rate=arl_val)
        return render_template('result.html', employee=emp, result=result)

    return render_template('index.html')

@main_bp.route('/api/calculate', methods=['POST'])
def api_calculate():
    data = request.get_json() or {}
    salary = data.get('salary')
    arl_rate = data.get('arl_rate')
    try:
        salary_val = float(salary)
    except Exception as e:
        return jsonify({'error':'Salario inválido'}), 400
    arl_val = None
    try:
        if arl_rate is not None:
            arl_val = float(arl_rate)
    except:
        pass
    res = calculate_contributions(salary_val, arl_rate=arl_val)
    return jsonify(res)

# --- Export helpers ---
from flask import send_file
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from openpyxl import Workbook

def generate_pdf_bytes(employee, result):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    x = 40
    y = height - 40
    c.setFont('Helvetica-Bold', 14)
    c.drawString(x, y, 'Reporte de Aportes - Régimen Laboral')
    y -= 30
    c.setFont('Helvetica', 11)
    c.drawString(x, y, f'Empleado: {employee.name}')
    y -= 20
    c.drawString(x, y, f'Salario base: {result.get("base_salary")} COP')
    y -= 30

    # Pension
    c.setFont('Helvetica-Bold', 12)
    c.drawString(x, y, 'Pensión')
    y -= 18
    c.setFont('Helvetica', 10)
    c.drawString(x, y, f'Empleado: {result["pension"]["employee_pct"]}% - {result["pension"]["employee_val"]} COP')
    y -= 14
    c.drawString(x, y, f'Empleador: {result["pension"]["employer_pct"]}% - {result["pension"]["employer_val"]} COP')
    y -= 20

    # Salud
    c.setFont('Helvetica-Bold', 12)
    c.drawString(x, y, 'Salud')
    y -= 18
    c.setFont('Helvetica', 10)
    c.drawString(x, y, f'Empleado: {result["health"]["employee_pct"]}% - {result["health"]["employee_val"]} COP')
    y -= 14
    c.drawString(x, y, f'Empleador: {result["health"]["employer_pct"]}% - {result["health"]["employer_val"]} COP')
    y -= 20

    # ARL and parafiscales
    c.setFont('Helvetica-Bold', 12)
    c.drawString(x, y, 'ARL & Parafiscales')
    y -= 18
    c.setFont('Helvetica', 10)
    c.drawString(x, y, f'ARL: {result["arl"]["pct"]}% - {result["arl"]["val"]} COP')
    y -= 14
    c.drawString(x, y, f'Parafiscales: {result["parafiscales"]["pct"]}% - {result["parafiscales"]["val"]} COP')
    y -= 20

    # Totals
    c.setFont('Helvetica-Bold', 12)
    c.drawString(x, y, 'Totales')
    y -= 18
    c.setFont('Helvetica', 10)
    totals = result['totals']
    c.drawString(x, y, f'Total empleado: {totals["employee_total"]} COP')
    y -= 14
    c.drawString(x, y, f'Total empleador: {totals["employer_total"]} COP')
    y -= 14
    c.drawString(x, y, f'Total combinado: {totals["combined_total"]} COP')

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer

def generate_xlsx_bytes(employee, result):
    wb = Workbook()
    ws = wb.active
    ws.title = "Aportes"

    ws.append(["Empleado", employee.name])
    ws.append(["Salario base", result.get("base_salary")])
    ws.append([])
    ws.append(["Pensión", "Porcentaje", "Valor (COP)"])
    ws.append(["Empleado", result['pension']['employee_pct'], result['pension']['employee_val']])
    ws.append(["Empleador", result['pension']['employer_pct'], result['pension']['employer_val']])
    ws.append([])
    ws.append(["Salud", "Porcentaje", "Valor (COP)"])
    ws.append(["Empleado", result['health']['employee_pct'], result['health']['employee_val']])
    ws.append(["Empleador", result['health']['employer_pct'], result['health']['employer_val']])
    ws.append([])
    ws.append(["ARL", result['arl']['pct'], result['arl']['val']])
    ws.append(["Parafiscales", result['parafiscales']['pct'], result['parafiscales']['val']])
    ws.append([])
    ws.append(["Totales", "", ""])
    totals = result['totals']
    ws.append(["Total empleado", totals['employee_total']])
    ws.append(["Total empleador", totals['employer_total']])
    ws.append(["Total combinado", totals['combined_total']])

    stream = BytesIO()
    wb.save(stream)
    stream.seek(0)
    return stream

@main_bp.route('/export/pdf/<int:employee_id>', methods=['GET'])
def export_pdf(employee_id):
    emp = Employee.query.get_or_404(employee_id)
    # reconstruct calculation
    result = calculate_contributions(emp.salary)
    pdf_bytes = generate_pdf_bytes(emp, result)
    filename = f"reporte_aportes_{emp.id}.pdf"
    return send_file(pdf_bytes, as_attachment=True, download_name=filename, mimetype='application/pdf')

@main_bp.route('/export/xlsx/<int:employee_id>', methods=['GET'])
def export_xlsx(employee_id):
    emp = Employee.query.get_or_404(employee_id)
    result = calculate_contributions(emp.salary)
    xlsx_bytes = generate_xlsx_bytes(emp, result)
    filename = f"reporte_aportes_{emp.id}.xlsx"
    return send_file(xlsx_bytes, as_attachment=True, download_name=filename, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
