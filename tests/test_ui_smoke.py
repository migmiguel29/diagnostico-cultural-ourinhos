"""Verifica se o aplicativo inteiro monta suas abas com as bases consolidadas."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

app = Path(__file__).resolve().parents[1] / "app.py"
at = AppTest.from_file(str(app), default_timeout=120).run()
erros = [getattr(x, "message", str(x)) for x in at.exception]
assert not erros, "Erro de execução no dashboard: " + " | ".join(erros)
print("OK: aplicação Streamlit carregou todas as seções sem exceções Python.")
