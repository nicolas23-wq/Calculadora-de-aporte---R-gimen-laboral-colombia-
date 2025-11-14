import os

def float_env(name, default=0.0):
    try:
        return float(os.getenv(name, default))
    except:
        return default

# Reads config from environment; easy to adjust without code change.
RATES = {
    'pension_employer': float_env('PENSION_EMPLOYER', 12.0),
    'pension_employee': float_env('PENSION_EMPLOYEE', 4.0),
    'health_employer': float_env('HEALTH_EMPLOYER', 8.5),
    'health_employee': float_env('HEALTH_EMPLOYEE', 4.0),
    'parafiscales_total': float_env('PARAFISCALES_TOTAL', 9.0),
    # minimal ARL default (riesgo I)
    'arl_risk_i': float_env('ARL_RISK_I', 0.522),
}

def calculate_contributions(salary, arl_rate=None):
    """Calculate social security contributions given a salary (monthly) and ARL rate (percent).
    Returns a dict with breakdowns (percentages and absolute values).
    """
    if arl_rate is None:
        arl_rate = RATES['arl_risk_i']

    base = float(salary)
    result = {}

    # pension
    pension_emp_pct = RATES['pension_employer']
    pension_emp_val = base * pension_emp_pct / 100.0
    pension_work_pct = RATES['pension_employee']
    pension_work_val = base * pension_work_pct / 100.0

    # health
    health_emp_pct = RATES['health_employer']
    health_emp_val = base * health_emp_pct / 100.0
    health_work_pct = RATES['health_employee']
    health_work_val = base * health_work_pct / 100.0

    # arl (employer pays)
    arl_pct = float(arl_rate)
    arl_val = base * arl_pct / 100.0

    # parafiscales (employer)
    parafiscales_pct = RATES['parafiscales_total']
    parafiscales_val = base * parafiscales_pct / 100.0

    # totals
    total_employee = pension_work_val + health_work_val
    total_employer = pension_emp_val + health_emp_val + arl_val + parafiscales_val

    result['base_salary'] = base
    result['pension'] = {
        'employee_pct': pension_work_pct,
        'employee_val': round(pension_work_val, 2),
        'employer_pct': pension_emp_pct,
        'employer_val': round(pension_emp_val, 2)
    }
    result['health'] = {
        'employee_pct': health_work_pct,
        'employee_val': round(health_work_val, 2),
        'employer_pct': health_emp_pct,
        'employer_val': round(health_emp_val, 2)
    }
    result['arl'] = {
        'pct': arl_pct,
        'val': round(arl_val, 2)
    }
    result['parafiscales'] = {
        'pct': parafiscales_pct,
        'val': round(parafiscales_val, 2)
    }
    result['totals'] = {
        'employee_total': round(total_employee, 2),
        'employer_total': round(total_employer, 2),
        'combined_total': round(total_employee + total_employer, 2)
    }
    return result
