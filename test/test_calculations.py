from app.calculations import calculate_contributions

def test_calculation_basic():
    # salary 1,000,000 COP with default ARL (0.522)
    res = calculate_contributions(1000000, arl_rate=0.522)
    assert 'pension' in res
    assert 'health' in res
    assert res['pension']['employee_val'] == round(1000000 * 4.0 / 100.0, 2)
    assert res['health']['employee_val'] == round(1000000 * 4.0 / 100.0, 2)
