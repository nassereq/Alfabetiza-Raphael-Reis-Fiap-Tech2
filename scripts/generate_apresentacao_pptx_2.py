"""Gera uma segunda versão, mais humana e didática, da apresentação da Fase 2."""
from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Apresentacao_Tech_Challenge_Fase2_Alfabetiza_2.pptx"
GUIDE = ROOT / "docs" / "APRESENTACAO_SLIDES_2.md"
KPIS_PATH = ROOT / "reports" / "executivo" / "kpis.json"

W = 13.333
H = 7.5

# Paleta inspirada em papel, marca-texto e anotações de aula.
PAPER = RGBColor(0xF7, 0xF3, 0xEA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x29, 0x27, 0x24)
MUTED = RGBColor(0x6E, 0x68, 0x60)
LINE = RGBColor(0xD8, 0xD0, 0xC3)
PINK = RGBColor(0xE8, 0x3E, 0x66)
BLUE = RGBColor(0x35, 0x68, 0x83)
GREEN = RGBColor(0x4F, 0x7D, 0x65)
MUSTARD = RGBColor(0xE4, 0xB9, 0x49)
CORAL = RGBColor(0xC9, 0x6B, 0x4B)
PALE_BLUE = RGBColor(0xDE, 0xEA, 0xED)
PALE_GREEN = RGBColor(0xE1, 0xEB, 0xE3)
PALE_PINK = RGBColor(0xF7, 0xDF, 0xE5)
PALE_YELLOW = RGBColor(0xF7, 0xEB, 0xC8)

TITLE_FONT = "Georgia"
BODY_FONT = "Aptos"
HAND_FONT = "Segoe Print"


def _rgb(value: RGBColor) -> str:
    return str(value)


def _add_run(paragraph, text, size=18, bold=False, color=INK, font=BODY_FONT, italic=False):
    run = paragraph.add_run()
    run.text = str(text)
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return run


def _text(
    slide,
    text,
    left,
    top,
    width,
    height,
    size=18,
    bold=False,
    color=INK,
    font=BODY_FONT,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    margin=0,
):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.space_after = Pt(0)
    _add_run(paragraph, text, size, bold, color, font)
    return box


def _rich_text(slide, chunks, left, top, width, height, size=18, align=PP_ALIGN.LEFT, font=BODY_FONT):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = 0
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    for text, bold, color in chunks:
        _add_run(paragraph, text, size, bold, color, font)
    return box


def _rect(slide, left, top, width, height, fill, line=None, radius=True, rotation=0):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(1.25)
    shape.rotation = rotation
    return shape


def _line(slide, left, top, width, height=0.025, color=LINE):
    return _rect(slide, left, top, width, height, color, radius=False)


def _paper(slide, ruled=False):
    _rect(slide, 0, 0, W, H, PAPER, radius=False)
    if ruled:
        for y in (1.62, 2.37, 3.12, 3.87, 4.62, 5.37, 6.12):
            _line(slide, 0.55, y, 12.2, 0.012, LINE)


def _title(slide, kicker, title, subtitle=None, dark=False):
    color = WHITE if dark else INK
    muted = PALE_BLUE if dark else MUTED
    _text(slide, kicker.upper(), 0.62, 0.28, 3.3, 0.28, 10, True, PINK, BODY_FONT)
    _text(slide, title, 0.62, 0.62, 12.0, 0.68, 27, True, color, TITLE_FONT)
    if subtitle:
        _text(slide, subtitle, 0.65, 1.25, 11.9, 0.34, 12, False, muted, BODY_FONT)


def _footer(slide, number, total, label=""):
    _line(slide, 0.62, 7.08, 12.1, 0.015, LINE)
    _text(slide, label, 0.64, 7.16, 5.0, 0.18, 8.5, False, MUTED)
    _text(slide, f"Raphael Nasser · RM 373863   {number}/{total}", 7.0, 7.16, 5.7, 0.18, 8.5, False, MUTED, align=PP_ALIGN.RIGHT)


def _notes(slide, timing, speech, action):
    slide.notes_slide.notes_text_frame.text = (
        f"TEMPO: {timing}\n\nO QUE MOSTRAR: {action}\n\nFALA SUGERIDA:\n{speech}"
    )


def _sticky(slide, left, top, width, height, title, body, fill=PALE_YELLOW, rotation=0, body_size=14):
    _rect(slide, left + 0.07, top + 0.07, width, height, LINE, radius=False, rotation=rotation)
    _rect(slide, left, top, width, height, fill, radius=False, rotation=rotation)
    _text(slide, title, left + 0.18, top + 0.16, width - 0.36, 0.35, 14, True, INK, HAND_FONT)
    _text(slide, body, left + 0.18, top + 0.62, width - 0.36, height - 0.78, body_size, False, INK)


def _tag(slide, left, top, width, text, fill, color=WHITE):
    _rect(slide, left, top, width, 0.42, fill, radius=True)
    _text(slide, text, left + 0.08, top + 0.08, width - 0.16, 0.21, 10.5, True, color, align=PP_ALIGN.CENTER)


def _arrow(slide, left, top, width, height=0.38, color=MUTED):
    shape = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def _dot(slide, left, top, diameter, fill):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(left), Inches(top), Inches(diameter), Inches(diameter))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    return shape


def _load_kpis():
    return json.loads(KPIS_PATH.read_text(encoding="utf-8"))


def _pt(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",")


def build() -> Path:
    kpis = _load_kpis()
    brasil = kpis["brasil"]
    municipio = kpis["municipio"]
    uf = kpis["uf"]

    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    blank = prs.slide_layouts[6]
    slides = []

    # 1 — Capa: uma pergunta, não um slogan corporativo.
    slide = prs.slides.add_slide(blank)
    _paper(slide)
    _rect(slide, 0, 0, 0.22, H, PINK, radius=False)
    _text(slide, "TECH CHALLENGE · FASE 2 · DATA PREPARE", 0.78, 0.62, 6.0, 0.32, 11, True, PINK)
    _text(slide, "Como transformar dados\nde alfabetização em\numa decisão confiável?", 0.78, 1.24, 7.75, 2.45, 31, True, INK, TITLE_FONT)
    _text(slide, "Uma pipeline híbrida construída a partir dos conceitos de arquitetura, SQL, NoSQL e ETL.", 0.82, 4.05, 6.85, 0.78, 17, False, MUTED)
    _sticky(slide, 8.7, 1.25, 3.55, 2.1, "ideia central", "dado bruto\n→ dado confiável\n→ ação educacional", PALE_YELLOW, -2, 18)
    _line(slide, 8.35, 4.15, 3.8, 0.04, BLUE)
    for x, color, label in ((8.45, CORAL, "BRONZE"), (9.72, GREEN, "SILVER"), (10.99, BLUE, "GOLD")):
        _dot(slide, x, 4.62, 0.48, color)
        _text(slide, label, x - 0.17, 5.22, 0.82, 0.25, 10, True, color, align=PP_ALIGN.CENTER)
    _text(slide, "Raphael Nasser Capistrano Reis", 0.82, 6.25, 5.8, 0.34, 15, True, INK)
    _text(slide, "RM 373863 · POSTECH / FIAP", 0.82, 6.65, 5.8, 0.26, 11, False, MUTED)
    _notes(
        slide,
        "0:00–0:15",
        "Olá. Eu sou Raphael Nasser Capistrano Reis. Nesta fase, eu parti de uma pergunta simples: como transformar dados públicos de alfabetização, que chegam separados, em uma informação realmente confiável para decisão?",
        "Apresente a pergunta da capa e olhe para a câmera.",
    )
    slides.append(slide)

    # 2 — Problema: informações separadas e uma pergunta de gestão.
    slide = prs.slides.add_slide(blank)
    _paper(slide, ruled=True)
    _title(slide, "ponto de partida", "Antes da tecnologia, havia uma pergunta de gestão")
    _sticky(slide, 0.78, 1.92, 2.15, 1.42, "resultado", "Como cada município está?", PALE_PINK, -2)
    _sticky(slide, 3.18, 2.08, 2.15, 1.42, "meta", "Qual era o resultado esperado?", PALE_YELLOW, 1.5)
    _sticky(slide, 0.92, 3.78, 2.15, 1.42, "território", "Onde concentrar atenção?", PALE_BLUE, 1)
    _sticky(slide, 3.34, 3.68, 2.15, 1.42, "alunos", "Qual é o contexto da avaliação?", PALE_GREEN, -1.5)
    _arrow(slide, 5.75, 3.12, 1.0, 0.5, MUTED)
    _rect(slide, 6.95, 1.92, 5.55, 3.85, WHITE, INK, radius=False)
    _text(slide, "A pergunta que orientou o projeto", 7.3, 2.24, 4.85, 0.36, 14, True, PINK, HAND_FONT)
    _text(slide, "Onde houve avanço,\nonde a meta não foi atingida\ne onde agir primeiro?", 7.3, 2.88, 4.65, 1.72, 25, True, INK, TITLE_FONT)
    _rich_text(slide, [("Referência: ", True, INK), ("743 pontos Saeb · 2º ano · compromisso até 2030", False, MUTED)], 7.3, 4.92, 4.65, 0.5, 12)
    _notes(
        slide,
        "0:15–0:45",
        "O problema não começou em uma ferramenta. Resultados, metas, território e dados de alunos estavam separados. A gestão precisava responder onde houve avanço, onde a meta não foi alcançada e quais territórios deveriam receber atenção primeiro. A referência do compromisso é 743 pontos na escala Saeb, com foco no segundo ano.",
        "Percorra os quatro papéis e termine na pergunta central.",
    )
    slides.append(slide)

    # 3 — Aprendizado: quatro disciplinas convertidas em decisões.
    slide = prs.slides.add_slide(blank)
    _paper(slide)
    _title(slide, "da aula para o projeto", "A Fase 2 ensinou a decidir antes de escolher ferramentas", "CRISP-DM · Data Understanding + Data Preparation")
    rows = [
        ("Arquitetura", "onde o dado vive e como cresce", "lake local + analítico BigQuery", PINK),
        ("Relacional", "como garantir estrutura e integridade", "dimensões, fatos, PKs, FKs e SQL", BLUE),
        ("NoSQL", "qual modelo serve ao padrão de acesso", "eventos JSON e persistência poliglota", GREEN),
        ("ETL / ELT", "como mover, transformar e operar", "batch + streaming + qualidade + FinOps", CORAL),
    ]
    for i, (discipline, lesson, choice, color) in enumerate(rows):
        y = 1.88 + i * 1.18
        _tag(slide, 0.72, y, 1.62, discipline, color)
        _text(slide, lesson, 2.63, y + 0.02, 3.45, 0.38, 14, False, INK)
        _arrow(slide, 6.28, y + 0.04, 0.65, 0.3, LINE)
        _text(slide, choice, 7.2, y - 0.02, 5.18, 0.46, 15, True, color)
        if i < len(rows) - 1:
            _line(slide, 0.72, y + 0.78, 11.7, 0.012, LINE)
    _text(slide, "aprendizado-chave: arquitetura é escolha consciente, não lista de buzzwords", 4.0, 6.48, 8.35, 0.35, 13, False, MUTED, HAND_FONT, PP_ALIGN.RIGHT)
    _notes(
        slide,
        "0:45–1:15",
        "Eu usei as quatro disciplinas como um roteiro de decisão. Arquitetura definiu onde os dados vivem. Banco relacional trouxe estrutura e integridade. NoSQL ajudou a escolher o modelo documental para eventos. E ETL e ELT organizaram a movimentação, a transformação, a operação e o custo. O principal aprendizado foi não escolher tecnologia antes de entender o problema.",
        "Leia cada disciplina junto com a escolha que apareceu no projeto.",
    )
    slides.append(slide)

    # 4 — Entidades: agrupamento didático em vez de sete cartões iguais.
    slide = prs.slides.add_slide(blank)
    _paper(slide)
    _title(slide, "dados", "Sete entidades oficiais formam uma única leitura", "Fonte principal: Base dos Dados / INEP")
    groups = [
        (0.75, 1.85, 2.55, 3.95, "TERRITÓRIO", ["UF", "Municípios"], PALE_BLUE, BLUE),
        (3.56, 1.85, 2.85, 3.95, "COMPROMISSO", ["Meta Brasil", "Meta por UF", "Meta municipal"], PALE_YELLOW, MUSTARD),
        (6.68, 1.85, 2.55, 3.95, "RESULTADO", ["Indicador municipal"], PALE_PINK, PINK),
        (9.50, 1.85, 2.55, 3.95, "CONTEXTO", ["Alunos"], PALE_GREEN, GREEN),
    ]
    for left, top, width, height, label, items, fill, accent in groups:
        _rect(slide, left, top, width, height, fill, radius=False)
        _text(slide, label, left + 0.2, top + 0.22, width - 0.4, 0.32, 11, True, accent)
        for idx, item in enumerate(items):
            y = top + 0.92 + idx * 0.85
            _dot(slide, left + 0.24, y + 0.05, 0.16, accent)
            _text(slide, item, left + 0.56, y, width - 0.78, 0.38, 15, True, INK)
    _arrow(slide, 5.58, 6.18, 2.18, 0.38, PINK)
    _text(slide, "integrar pelo grão correto", 3.02, 6.17, 2.35, 0.3, 12, False, MUTED, HAND_FONT, PP_ALIGN.RIGHT)
    _text(slide, "comparar resultado × meta", 7.98, 6.17, 2.45, 0.3, 12, False, MUTED, HAND_FONT)
    _notes(
        slide,
        "1:15–1:40",
        "Eu integrei sete entidades oficiais, mas organizei a leitura em quatro perguntas: território, compromisso, resultado e contexto. O cuidado principal foi respeitar o grão de cada tabela e relacionar município, ano, indicador e meta sem duplicar informação.",
        "Mostre os quatro grupos e explique que eles respondem partes diferentes da mesma pergunta.",
    )
    slides.append(slide)

    # 5 — Pipeline: entradas híbridas convergem para a arquitetura medalhão.
    slide = prs.slides.add_slide(blank)
    _paper(slide)
    _title(slide, "implementação", "O caminho do dado: preservar, tratar, validar e publicar")
    _text(slide, "histórico", 0.75, 1.78, 1.25, 0.3, 12, True, BLUE, HAND_FONT)
    _rect(slide, 0.75, 2.18, 1.6, 0.74, PALE_BLUE, BLUE)
    _text(slide, "BATCH", 0.9, 2.38, 1.3, 0.26, 15, True, BLUE, align=PP_ALIGN.CENTER)
    _text(slide, "atualizações", 0.75, 3.53, 1.35, 0.3, 12, True, GREEN, HAND_FONT)
    _rect(slide, 0.75, 3.95, 1.6, 0.74, PALE_GREEN, GREEN)
    _text(slide, "EVENTOS", 0.86, 4.15, 1.38, 0.26, 15, True, GREEN, align=PP_ALIGN.CENTER)
    _arrow(slide, 2.48, 2.66, 0.7, 0.34, LINE)
    _arrow(slide, 2.48, 3.86, 0.7, 0.34, LINE)
    stages = [
        (3.35, "BRONZE", "preserva", "bruto + metadados", CORAL, PALE_PINK),
        (5.62, "SILVER", "organiza", "tipos + chaves + joins", GREEN, PALE_GREEN),
        (8.02, "QUALIDADE", "protege", "12 regras automáticas", MUSTARD, PALE_YELLOW),
        (10.48, "GOLD", "entrega", "indicadores prontos", BLUE, PALE_BLUE),
    ]
    for left, label, verb, body, color, fill in stages:
        _rect(slide, left, 2.25, 1.85, 2.45, fill, color, radius=False)
        _text(slide, label, left + 0.14, 2.52, 1.57, 0.3, 13, True, color, align=PP_ALIGN.CENTER)
        _text(slide, verb, left + 0.14, 3.08, 1.57, 0.32, 16, True, INK, TITLE_FONT, PP_ALIGN.CENTER)
        _text(slide, body, left + 0.16, 3.65, 1.53, 0.62, 12, False, MUTED, align=PP_ALIGN.CENTER)
    for x in (5.22, 7.62, 10.02):
        _arrow(slide, x, 3.28, 0.38, 0.34, LINE)
    _rect(slide, 7.98, 5.22, 4.34, 0.82, WHITE, PINK, radius=False)
    _text(slide, "se uma regra falha, a Gold não é publicada", 8.18, 5.45, 3.95, 0.28, 13, True, PINK, HAND_FONT, PP_ALIGN.CENTER)
    _text(slide, "ETL local + ELT no BigQuery", 0.75, 5.72, 5.6, 0.38, 16, True, INK)
    _text(slide, "SOR = Bronze · SOT = Silver · SPEC = Gold", 0.75, 6.18, 5.8, 0.28, 11, False, MUTED)
    _notes(
        slide,
        "1:40–2:15",
        "O histórico entra em batch e as atualizações são representadas por eventos. Na Bronze eu preservo o dado e a rastreabilidade. Na Silver eu padronizo tipos, resolvo chaves e faço as integrações. Depois vêm doze regras automáticas. A Gold só é publicada quando todas passam. Localmente o fluxo é ETL; no BigQuery também há transformações próximas ao armazenamento, caracterizando ELT.",
        "Siga as duas entradas até a Gold e pare no aviso do gate de qualidade.",
    )
    slides.append(slide)

    # 6 — Escolhas e limites: transparência reduz o tom artificial/promocional.
    slide = prs.slides.add_slide(blank)
    _paper(slide)
    _title(slide, "decisões", "O que eu implementei — e o que ficou como referência")
    _text(slide, "CONCEITO DA AULA", 0.75, 1.65, 2.35, 0.28, 10, True, MUTED)
    _text(slide, "ESCOLHA NO PROJETO", 3.25, 1.65, 4.25, 0.28, 10, True, MUTED)
    _text(slide, "LIMITE / TRADE-OFF", 8.05, 1.65, 4.55, 0.28, 10, True, MUTED)
    decisions = [
        ("Lakehouse", "Parquet local + Gold/BigQuery", "pragmático, sem Databricks", PINK),
        ("Processamento", "Pandas e SQL reproduzíveis", "Spark é opção de escala, não implantação", BLUE),
        ("NoSQL", "eventos documentais JSON", "Kafka tem file-sink para demo local", GREEN),
        ("Data Mesh", "produto educacional com contrato de qualidade", "não implementei uma malha organizacional", CORAL),
        ("Banco vetorial", "potencial futuro para busca semântica", "não faz parte da solução entregue", MUSTARD),
    ]
    for idx, (concept, choice, limit, color) in enumerate(decisions):
        y = 2.08 + idx * 0.88
        _rect(slide, 0.75, y, 0.12, 0.56, color, radius=False)
        _text(slide, concept, 1.04, y + 0.05, 2.05, 0.36, 14, True, INK)
        _text(slide, choice, 3.25, y + 0.05, 4.25, 0.42, 14, False, INK)
        _text(slide, limit, 8.05, y + 0.05, 4.55, 0.44, 13, False, MUTED)
        _line(slide, 0.75, y + 0.68, 11.85, 0.01, LINE)
    _text(slide, "ser tecnicamente honesto também é parte da qualidade", 6.65, 6.56, 5.8, 0.3, 12, False, PINK, HAND_FONT, PP_ALIGN.RIGHT)
    _notes(
        slide,
        "2:15–2:50",
        "Eu procurei ser explícito sobre escolhas e limites. O lakehouse é pragmático, com Parquet local e BigQuery analítico. Usei Pandas e SQL porque são reproduzíveis neste volume; Spark e Databricks aparecem como caminhos de escala, não como componentes implantados. Os eventos são documentos JSON, e o Kafka possui uma alternativa file-sink para demonstração. Data Mesh e banco vetorial foram estudados, mas não são entregas deste projeto.",
        "Compare rapidamente a escolha concreta com o limite declarado em cada linha.",
    )
    slides.append(slide)

    # 7 — Qualidade e relacional: dois mecanismos que sustentam confiança.
    slide = prs.slides.add_slide(blank)
    _paper(slide)
    _title(slide, "confiabilidade", "Qualidade não é uma etapa final; ela está no desenho")
    _text(slide, "estrutura relacional", 0.75, 1.65, 3.6, 0.32, 13, True, BLUE, HAND_FONT)
    _rect(slide, 0.82, 2.10, 2.0, 0.75, PALE_BLUE, BLUE, radius=False)
    _text(slide, "dim_uf", 1.02, 2.33, 1.6, 0.28, 15, True, BLUE, align=PP_ALIGN.CENTER)
    _rect(slide, 0.82, 3.35, 2.0, 0.75, PALE_BLUE, BLUE, radius=False)
    _text(slide, "dim_municipio", 0.98, 3.58, 1.68, 0.28, 14, True, BLUE, align=PP_ALIGN.CENTER)
    _arrow(slide, 1.55, 2.88, 0.5, 0.3, LINE)
    _rect(slide, 3.55, 2.52, 2.35, 1.2, PALE_PINK, PINK, radius=False)
    _text(slide, "fatos anuais", 3.82, 2.76, 1.82, 0.28, 15, True, PINK, align=PP_ALIGN.CENTER)
    _text(slide, "indicador + metas", 3.82, 3.17, 1.82, 0.24, 11.5, False, MUTED, align=PP_ALIGN.CENTER)
    _arrow(slide, 2.88, 3.0, 0.55, 0.3, LINE)
    _text(slide, "PKs evitam duplicidade · FKs preservam integridade · índices apoiam leitura", 0.82, 4.62, 5.12, 0.7, 13, False, INK)
    _line(slide, 6.55, 1.72, 0.02, 4.75, LINE)
    _text(slide, "gate automático", 7.02, 1.65, 3.6, 0.32, 13, True, GREEN, HAND_FONT)
    checks = ["schema e tipos", "chaves e nulos", "duplicidade", "faixas válidas", "cobertura territorial", "indicador × meta"]
    for idx, check in enumerate(checks):
        col, row = divmod(idx, 3)
        x = 7.05 + col * 2.7
        y = 2.18 + row * 0.9
        _dot(slide, x, y + 0.06, 0.24, GREEN)
        _text(slide, "✓", x + 0.035, y + 0.02, 0.18, 0.22, 11, True, WHITE, align=PP_ALIGN.CENTER)
        _text(slide, check, x + 0.42, y, 2.05, 0.4, 13, False, INK)
    _rect(slide, 7.02, 5.1, 5.05, 0.92, PALE_GREEN, GREEN, radius=False)
    _text(slide, "12/12 regras aprovadas", 7.28, 5.35, 4.52, 0.32, 19, True, GREEN, TITLE_FONT, PP_ALIGN.CENTER)
    _notes(
        slide,
        "2:50–3:20",
        "A confiança foi construída em duas frentes. No modelo relacional, chaves primárias evitam duplicidade, chaves estrangeiras protegem os relacionamentos e índices apoiam as consultas. Na pipeline, doze controles verificam schema, chaves, nulos, faixas, cobertura e coerência entre indicador e meta. Nesta execução, as doze regras passaram.",
        "Mostre primeiro a estrutura relacional e depois o gate automático.",
    )
    slides.append(slide)

    # 8 — Resultado nacional: um gráfico e uma leitura, sem painel de cartões.
    slide = prs.slides.add_slide(blank)
    _paper(slide)
    _title(slide, "resultado", "A Gold transforma milhares de linhas em uma leitura direta", "Taxa média municipal de alfabetização")
    series = brasil["taxa_media_por_ano"]
    chart_data = CategoryChartData()
    chart_data.categories = list(series.keys())
    chart_data.add_series("Taxa média (%)", tuple(series.values()))
    chart = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.72), Inches(1.72), Inches(6.45), Inches(4.82), chart_data).chart
    chart.has_legend = False
    chart.chart_style = 10
    chart.value_axis.minimum_scale = 0
    chart.value_axis.maximum_scale = 100
    chart.value_axis.has_major_gridlines = True
    chart.value_axis.tick_labels.font.name = BODY_FONT
    chart.value_axis.tick_labels.font.size = Pt(10)
    chart.category_axis.tick_labels.font.name = BODY_FONT
    chart.category_axis.tick_labels.font.size = Pt(12)
    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.number_format = '0.00"%"'
    plot.data_labels.font.name = BODY_FONT
    plot.data_labels.font.size = Pt(13)
    plot.series[0].format.fill.solid()
    plot.series[0].format.fill.fore_color.rgb = BLUE
    _text(slide, f"+{_pt(brasil['delta_pp_vs_primeiro_ano'])} p.p.", 7.8, 1.95, 4.4, 0.72, 30, True, PINK, TITLE_FONT)
    _text(slide, "de 2023 para 2024", 7.84, 2.68, 3.4, 0.34, 13, False, MUTED)
    _line(slide, 7.82, 3.28, 3.95, 0.035, MUSTARD)
    _rich_text(slide, [(f"{brasil['n_municipios_ultimo']:,}".replace(",", "."), True, INK), (" municípios analisados", False, MUTED)], 7.82, 3.62, 4.55, 0.46, 17)
    _rich_text(slide, [(_pt(municipio["pct_atingiu_meta"]), True, INK), ("% atingiram a meta", False, MUTED)], 7.82, 4.35, 4.55, 0.46, 17)
    _sticky(slide, 7.72, 5.12, 4.4, 1.02, "leitura", "houve avanço, mas quase metade dos municípios ainda ficou abaixo da meta", PALE_YELLOW, -1, 13)
    _notes(
        slide,
        "3:20–3:55",
        "A Gold permite uma leitura nacional imediata. A média municipal passou de 60,47 por cento em 2023 para 63,17 em 2024, avanço de 2,7 pontos percentuais. A base cobre 5.516 municípios. Ao mesmo tempo, apenas 53,3 por cento atingiram a meta. Portanto, o avanço existe, mas não é suficiente para concluir que o desafio está resolvido.",
        "Comece no gráfico e finalize na anotação amarela.",
    )
    slides.append(slide)

    # 9 — Território: a média nacional esconde extremos.
    slide = prs.slides.add_slide(blank)
    _paper(slide)
    _title(slide, "resultado", "A média nacional esconde desigualdades territoriais", f"Estados selecionados · {uf['ano']}")
    selected = uf["menor_taxa"] + uf["maior_taxa"]
    values = [item["pct"] for item in selected]
    chart_data = CategoryChartData()
    chart_data.categories = [item["sigla_uf"] for item in selected]
    chart_data.add_series("Taxa média (%)", tuple(values))
    chart = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.72), Inches(1.65), Inches(7.55), Inches(5.1), chart_data).chart
    chart.has_legend = False
    chart.chart_style = 10
    chart.value_axis.minimum_scale = 0
    chart.value_axis.maximum_scale = 100
    chart.value_axis.tick_labels.font.name = BODY_FONT
    chart.value_axis.tick_labels.font.size = Pt(9)
    chart.category_axis.tick_labels.font.name = BODY_FONT
    chart.category_axis.tick_labels.font.size = Pt(12)
    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.number_format = '0.00"%"'
    plot.data_labels.font.name = BODY_FONT
    plot.data_labels.font.size = Pt(11)
    for idx, point in enumerate(plot.series[0].points):
        point.format.fill.solid()
        point.format.fill.fore_color.rgb = CORAL if idx < len(uf["menor_taxa"]) else GREEN
    spread = max(values) - min(values)
    _text(slide, f"{_pt(spread)} p.p.", 8.8, 2.02, 3.55, 0.72, 30, True, PINK, TITLE_FONT, PP_ALIGN.CENTER)
    _text(slide, "de amplitude entre os estados exibidos", 8.88, 2.78, 3.35, 0.64, 13, False, MUTED, align=PP_ALIGN.CENTER)
    _sticky(slide, 8.75, 3.85, 3.7, 1.55, "o que isso muda?", "A política é nacional, mas a prioridade de ação precisa ser territorial.", PALE_BLUE, 1, 14)
    _text(slide, "não basta acompanhar a média", 8.72, 5.82, 3.82, 0.35, 13, False, PINK, HAND_FONT, PP_ALIGN.CENTER)
    _notes(
        slide,
        "3:55–4:25",
        "Quando eu abro o resultado por território, a média nacional deixa de contar toda a história. Entre os estados exibidos, a amplitude chega a 53,7 pontos percentuais. A política é nacional, mas a prioridade de atuação precisa considerar realidades locais muito diferentes.",
        "Compare as barras menores e maiores e depois destaque a amplitude.",
    )
    slides.append(slide)

    # 10 — Fechamento: aprendizados, custo e próximo uso responsável.
    slide = prs.slides.add_slide(blank)
    _rect(slide, 0, 0, W, H, INK, radius=False)
    _title(slide, "encerramento", "O que eu levo da Fase 2", "Uma solução útil precisa ser confiável, explicável e sustentável.", dark=True)
    lessons = [
        ("01", "Preparar dados é parte central da ciência de dados.", PINK),
        ("02", "Qualidade e integridade precisam bloquear erros antes da análise.", MUSTARD),
        ("03", "Escala e custo são decisões de arquitetura, não detalhes finais.", GREEN),
    ]
    for idx, (num, text, color) in enumerate(lessons):
        y = 1.92 + idx * 1.18
        _text(slide, num, 0.78, y, 0.55, 0.42, 18, True, color, HAND_FONT)
        _text(slide, text, 1.55, y - 0.02, 6.1, 0.56, 17, False, WHITE)
        _line(slide, 1.55, y + 0.7, 5.95, 0.012, RGBColor(0x4A, 0x47, 0x43))
    _rect(slide, 8.15, 1.82, 4.35, 3.92, PAPER, radius=False)
    _text(slide, "entrega concreta", 8.48, 2.12, 3.7, 0.34, 13, True, PINK, HAND_FONT)
    _text(slide, "dados integrados", 8.5, 2.76, 3.5, 0.34, 18, True, INK, TITLE_FONT)
    _text(slide, "↓", 9.96, 3.20, 0.55, 0.38, 18, True, PINK, align=PP_ALIGN.CENTER)
    _text(slide, "evidência confiável", 8.5, 3.66, 3.5, 0.34, 18, True, INK, TITLE_FONT)
    _text(slide, "↓", 9.96, 4.10, 0.55, 0.38, 18, True, PINK, align=PP_ALIGN.CENTER)
    _text(slide, "ação educacional", 8.5, 4.56, 3.5, 0.34, 18, True, INK, TITLE_FONT)
    _text(slide, "FinOps: dry-run de ~272 MB, partição, clustering e limite de bytes.", 0.8, 5.87, 6.95, 0.52, 12, False, PALE_BLUE)
    _text(slide, "IA é um próximo uso possível da Gold — com governança e dados agregados.", 0.8, 6.43, 7.4, 0.42, 12, False, PALE_GREEN)
    _text(slide, "Obrigado.", 9.18, 6.37, 3.0, 0.52, 22, True, WHITE, TITLE_FONT, PP_ALIGN.RIGHT)
    _notes(
        slide,
        "4:25–4:55",
        "O principal aprendizado desta fase é que preparar dados não é um trabalho auxiliar: é o que sustenta toda análise posterior. A solução entregue integra os dados, controla qualidade e custo e produz evidências para ação educacional. A mesma Gold pode apoiar aplicações futuras de inteligência artificial, desde que com governança e preferência por dados agregados. Obrigado.",
        "Percorra os três aprendizados, termine no fluxo da entrega e olhe para a câmera.",
    )
    slides.append(slide)

    total = len(slides)
    labels = [
        "", "Problema", "Conceitos da Fase 2", "Dados", "Pipeline",
        "Decisões e limites", "Qualidade", "Resultado nacional", "Território", "",
    ]
    for index, slide in enumerate(slides, 1):
        if index not in (1, total):
            _footer(slide, index, total, labels[index - 1])

    prs.core_properties.title = "Tech Challenge Fase 2 — Alfabetização"
    prs.core_properties.subject = "Data Prepare: arquitetura, SQL, NoSQL, ETL e FinOps"
    prs.core_properties.author = "Raphael Nasser Capistrano Reis"
    prs.core_properties.comments = "Apresentação didática baseada no material da Fase 2 e nas evidências do projeto."

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    GUIDE.write_text(
        "\n".join(
            [
                "# Apresentação 2 — Tech Challenge Fase 2",
                "",
                "Arquivo: [`Apresentacao_Tech_Challenge_Fase2_Alfabetiza_2.pptx`](Apresentacao_Tech_Challenge_Fase2_Alfabetiza_2.pptx)",
                "",
                "## Proposta",
                "",
                "Narrativa didática e pessoal, organizada como uma explicação de decisões: problema → conceitos aprendidos → implementação → resultados → aprendizados.",
                "",
                "## Sequência — 10 slides / aproximadamente 4min55s",
                "",
                "1. Pergunta de abertura — 15s",
                "2. Problema de gestão — 30s",
                "3. Conceitos da Fase 2 aplicados — 30s",
                "4. Sete entidades oficiais — 25s",
                "5. Pipeline híbrida e arquitetura medalhão — 35s",
                "6. Decisões e limites técnicos — 35s",
                "7. Modelo relacional e qualidade — 30s",
                "8. Resultado nacional — 35s",
                "9. Desigualdade territorial — 30s",
                "10. Aprendizados, FinOps e encerramento — 30s",
                "",
                "Cada slide contém notas com tempo, orientação visual e fala sugerida.",
                "",
                "## Regenerar",
                "",
                "```powershell",
                "python scripts/generate_apresentacao_pptx_2.py",
                "```",
            ]
        ),
        encoding="utf-8",
    )
    return OUT


if __name__ == "__main__":
    print(f"Salvo: {build()}")
