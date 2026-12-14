from data_processor import prepare_sales
from metrics import average_ticket, total_orders, total_revenue

def test_metrics_use_only_completed_orders(tmp_path):
    data = """data;pedido;categoria;status;cliente;cidade;quantidade;preco
01/01/2026;P1;Eletronicos;Concluido;C1;Recife;2;100
02/01/2026;P2;Eletronicos;Cancelado;C2;Recife;1;200
03/01/2026;P3;Moda;Concluido;C1;Olinda;1;50
"""
    path = tmp_path / "sales.csv"
    path.write_text(data, encoding="utf-8")
    df = prepare_sales(path)
    assert total_revenue(df) == 250
    assert total_orders(df) == 2
    assert average_ticket(df) == 125
