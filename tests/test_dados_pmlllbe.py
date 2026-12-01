"""Regressão da integração PMLLLBE: qualidade dos arquivos e preservação do painel."""
import csv
import json
import re
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]/"data"
esperados={
    "pml_autores.csv":22,
    "pml_acoes_literarias.csv":13,
    "pml_bibliotecas.csv":14,
    "escolas.csv":31,
    "agentes.csv":7,
}
registros={}
for arquivo,total in esperados.items():
    texto=(BASE/arquivo).read_text(encoding="utf-8-sig")
    with (BASE/arquivo).open(newline="",encoding="utf-8-sig") as f:
        linhas=list(csv.DictReader(f))
    assert len(linhas)==total,(arquivo,len(linhas),total)
    assert len(set(r["id"] for r in linhas))==total,arquivo
    assert not re.search(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",texto), arquivo
    assert not re.search(r"(?<!\d)(?:\+55\s*)?(?:\(?14\)?[ -]?)?9\d{4}[ -]?\d{4}(?!\d)",texto),arquivo
    registros[arquivo]=linhas

assert len({(x["latitude"],x["longitude"]) for x in registros["escolas.csv"]})==29
assert sum("sim"==x["integrar_forum"].lower() for x in registros["pml_autores.csv"])==16
assert sum("Sim, todas" in x["gratuitas"] for x in registros["pml_acoes_literarias.csv"])==13
assert sum(x["tipo_equipamento"]=="Biblioteca" for x in registros["pml_bibliotecas.csv"])==12
assert len(set(x["origem"] for x in registros["pml_acoes_literarias.csv"]))==2
m=json.loads((BASE/"manifesto_integracao.json").read_text(encoding="utf-8"))
assert m["contagens"]["formulario_respostas_total"]==87
assert len(m["duplicatas_de_arquivo_ignoradas"])==2
print("OK: 31 escolas, 7 iniciativas, 22 autores, 13 ações, 14 bibliotecas; sem e-mails/telefones.")
