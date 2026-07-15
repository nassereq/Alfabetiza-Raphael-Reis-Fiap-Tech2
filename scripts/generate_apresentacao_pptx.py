"""Gera o deck didático do vídeo executivo do Tech Challenge Fase 2."""
from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Apresentacao_Tech_Challenge_Fase2_Alfabetiza.pptx"
KPIS_PATH = ROOT / "reports" / "executivo" / "kpis.json"

NAVY = RGBColor(0x0B, 0x2C, 0x4A)
TEAL = RGBColor(0x0D, 0x7A, 0x6F)
ORANGE = RGBColor(0xE8, 0x7A, 0x2E)
BLUE = RGBColor(0x2F, 0x75, 0xB5)
GREEN = RGBColor(0x38, 0x8E, 0x6A)
RED = RGBColor(0xC4, 0x4E, 0x52)
LIGHT = RGBColor(0xF4, 0xF7, 0xFA)
SOFT = RGBColor(0xDF, 0xE7, 0xEE)
MUTED = RGBColor(0x55, 0x65, 0x74)
DARK = RGBColor(0x1D, 0x2A, 0x33)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def _run(paragraph, text, size=18, bold=False, color=DARK):
    run = paragraph.add_run()
    run.text = str(text)
    run.font.name = "Aptos"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return run


def _background(slide, color=LIGHT):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    tree = slide.shapes._spTree
    tree.remove(shape._element)
    tree.insert(2, shape._element)


def _text(slide, text, left, top, width, height, size=18, bold=False, color=DARK, align=None):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    box.text_frame.word_wrap = True
    box.text_frame.margin_left = 0
    box.text_frame.margin_right = 0
    p = box.text_frame.paragraphs[0]
    if align is not None:
        p.alignment = align
    _run(p, text, size, bold, color)
    return box


def _header(slide, title, subtitle=None):
    _text(slide, title, 0.55, 0.25, 12.2, 0.48, 27, True, NAVY)
    if subtitle:
        _text(slide, subtitle, 0.55, 0.74, 12.2, 0.3, 12, False, MUTED)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.08), Inches(12.2), Inches(0.06))
    line.fill.solid()
    line.fill.fore_color.rgb = TEAL
    line.line.fill.background()


def _footer(slide, number, total):
    _text(
        slide,
        f"Raphael Reis · RM 373863 · Tech Challenge Fase 2 · {number}/{total}",
        0.55,
        7.15,
        12.2,
        0.2,
        9,
        False,
        MUTED,
        PP_ALIGN.RIGHT,
    )


def _notes(slide, timing, speech):
    slide.notes_slide.notes_text_frame.text = f"TEMPO: {timing}\n\nFALA SUGERIDA:\n{speech}"


def _pt_decimal(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",")


def _card(slide, left, top, width, height, title, body, color=TEAL, body_size=16):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = SOFT
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.12), Inches(height)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = color
    accent.line.fill.background()
    _text(slide, title, left + 0.28, top + 0.18, width - 0.48, 0.35, 16, True, NAVY)
    box = slide.shapes.add_textbox(
        Inches(left + 0.28), Inches(top + 0.64), Inches(width - 0.5), Inches(height - 0.82)
    )
    tf = box.text_frame
    tf.word_wrap = True
    for index, line in enumerate(body.split("\n")):
        p = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        p.space_after = Pt(5)
        _run(p, line, body_size, False, MUTED)


def _metric(slide, left, top, width, value, label, color=TEAL):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(1.48)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = SOFT
    _text(slide, value, left + 0.1, top + 0.18, width - 0.2, 0.56, 29, True, color, PP_ALIGN.CENTER)
    _text(slide, label, left + 0.12, top + 0.84, width - 0.24, 0.42, 12, False, MUTED, PP_ALIGN.CENTER)


def _pill(slide, left, top, width, title, color=TEAL):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.64)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    box = _text(slide, title, left + 0.06, top + 0.15, width - 0.12, 0.3, 13, True, WHITE, PP_ALIGN.CENTER)
    box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE


def _load_kpis():
    if KPIS_PATH.exists():
        return json.loads(KPIS_PATH.read_text(encoding="utf-8"))
    return {
        "brasil": {
            "ultimo_ano": 2024,
            "taxa_media_ultimo": 63.17,
            "n_municipios_ultimo": 5516,
            "n_atingiram_meta_ultimo": 2940,
            "taxa_media_por_ano": {"2023": 60.47, "2024": 63.17},
            "meta_pct_ultimo": 59.9,
            "gap_meta_ultimo": 3.27,
            "delta_pp_vs_primeiro_ano": 2.7,
        },
        "municipio": {"pct_atingiu_meta": 53.3},
        "uf": {
            "ano": 2024,
            "menor_taxa": [
                {"sigla_uf": "BA", "pct": 36.56},
                {"sigla_uf": "SE", "pct": 36.91},
                {"sigla_uf": "RN", "pct": 42.53},
            ],
            "maior_taxa": [
                {"sigla_uf": "ES", "pct": 78.62},
                {"sigla_uf": "GO", "pct": 80.26},
                {"sigla_uf": "CE", "pct": 90.29},
            ],
        },
    }


def build() -> Path:
    kpis = _load_kpis()
    brasil = kpis.get("brasil", {})
    municipio = kpis.get("municipio", {})
    uf = kpis.get("uf", {})

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    slides = []

    # 1 — Capa
    slide = prs.slides.add_slide(blank)
    _background(slide, NAVY)
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(5.62), Inches(13.333), Inches(1.88))
    band.fill.solid()
    band.fill.fore_color.rgb = TEAL
    band.line.fill.background()
    _text(slide, "Dados públicos para decisões educacionais", 0.8, 1.72, 11.8, 0.65, 36, True, WHITE)
    _text(slide, "Pipeline híbrida · Bronze → Silver → Gold", 0.8, 2.58, 11.8, 0.5, 22, False, RGBColor(0xC9, 0xE2, 0xE8))
    _text(slide, "Indicador Criança Alfabetizada", 0.8, 3.28, 11.8, 0.42, 18, True, ORANGE)
    _text(slide, "Raphael Nasser Capistrano Reis · RM 373863 · POSTECH / FIAP", 0.8, 6.12, 11.8, 0.4, 16, True, WHITE)
    _notes(
        slide,
        "0:00–0:15",
        "Olá. Eu sou Raphael Nasser Capistrano Reis e vou apresentar a pipeline híbrida que construí para transformar dados públicos de alfabetização em evidências úteis para a gestão educacional.",
    )
    slides.append(slide)

    # 2 — Problema
    slide = prs.slides.add_slide(blank)
    _background(slide)
    _header(slide, "1. Por que este projeto existe?", "Uma política nacional precisa de dados integrados e confiáveis")
    _metric(slide, 0.65, 1.55, 3.7, "743", "pontos Saeb: referência de alfabetização", TEAL)
    _metric(slide, 4.82, 1.55, 3.7, "2º ano", "momento esperado para alfabetização", BLUE)
    _metric(slide, 8.98, 1.55, 3.7, "2030", "horizonte do compromisso nacional", ORANGE)
    _card(
        slide,
        0.65,
        3.45,
        12.03,
        2.55,
        "O desafio",
        "Resultados, metas, território e dados de alunos estavam separados.\nSem integração, fica difícil saber onde o desempenho avançou, onde a meta não foi alcançada e quais territórios devem ser priorizados.",
        ORANGE,
        19,
    )
    _notes(
        slide,
        "0:15–0:50",
        "Eu parti do Compromisso Nacional Criança Alfabetizada. A referência é 743 pontos na escala Saeb, com foco no segundo ano do ensino fundamental. O problema é que resultados, metas, território e registros de alunos chegam separados. Eu construí a integração para que a liderança consiga enxergar avanço, distância da meta e prioridade de atuação com mais segurança.",
    )
    slides.append(slide)

    # 3 — Fontes
    slide = prs.slides.add_slide(blank)
    _background(slide)
    _header(slide, "2. Sete entidades oficiais, uma visão integrada", "Fonte: Base dos Dados / INEP")
    pills = [
        ("UF", TEAL),
        ("Municípios", TEAL),
        ("Meta Brasil", BLUE),
        ("Metas por UF", BLUE),
        ("Metas municipais", BLUE),
        ("Alunos", ORANGE),
        ("Indicador", ORANGE),
    ]
    for index, (label, color) in enumerate(pills):
        row, col = divmod(index, 4)
        width = 2.75 if row == 0 else 3.55
        left = 0.7 + col * 3.08 if row == 0 else 1.08 + col * 3.93
        _pill(slide, left, 1.65 + row * 1.15, width, label, color)
    _card(
        slide,
        0.7,
        4.28,
        5.82,
        1.72,
        "Processamento local",
        "Amostra determinística de alunos oficiais\npara reduzir custo e memória.",
        TEAL,
        16,
    )
    _card(
        slide,
        6.82,
        4.28,
        5.82,
        1.72,
        "Processamento cloud",
        "Tabela completa de alunos no BigQuery\ncom particionamento e clustering.",
        BLUE,
        16,
    )
    _notes(
        slide,
        "0:50–1:20",
        "Eu integrei sete entidades analíticas baseadas em tabelas oficiais: UF, municípios, indicador municipal, três níveis de meta e alunos. No ambiente local eu uso uma amostra determinística de alunos oficiais para controlar custo e memória. No desenho BigQuery, eu mantenho a tabela completa.",
    )
    slides.append(slide)

    # 4 — Fluxo
    slide = prs.slides.add_slide(blank)
    _background(slide)
    _header(slide, "3. Como a pipeline funciona", "Batch + streaming com controle de qualidade antes da Gold")
    stages = [
        ("Ingestão", "Histórico batch\n+ eventos", BLUE),
        ("Bronze", "Bruto e\nrastreável", ORANGE),
        ("Silver", "Limpo e\nintegrado", TEAL),
        ("Qualidade", "12 regras\nautomáticas", GREEN),
        ("Gold", "Pronto para\ndecisão", NAVY),
    ]
    for index, (title, body, color) in enumerate(stages):
        left = 0.42 + index * 2.58
        shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(2.05), Inches(2.18), Inches(3.25)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = WHITE
        shape.line.color.rgb = color
        _text(slide, str(index + 1), left + 0.77, 2.28, 0.64, 0.64, 25, True, WHITE, PP_ALIGN.CENTER)
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(left + 0.76), Inches(2.2), Inches(0.66), Inches(0.66))
        circle.fill.solid()
        circle.fill.fore_color.rgb = color
        circle.line.fill.background()
        _text(slide, str(index + 1), left + 0.87, 2.34, 0.44, 0.3, 17, True, WHITE, PP_ALIGN.CENTER)
        _text(slide, title, left + 0.16, 3.08, 1.86, 0.42, 17, True, NAVY, PP_ALIGN.CENTER)
        _text(slide, body, left + 0.16, 3.72, 1.86, 0.9, 15, False, MUTED, PP_ALIGN.CENTER)
        if index < len(stages) - 1:
            arrow = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW, Inches(left + 2.18), Inches(3.38), Inches(0.4), Inches(0.38)
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = SOFT
            arrow.line.fill.background()
    _text(slide, "Se a qualidade falhar, a Gold não é publicada.", 0.7, 5.85, 11.95, 0.48, 20, True, RED, PP_ALIGN.CENTER)
    _notes(
        slide,
        "1:20–2:10",
        "Eu desenhei um fluxo ETL e ELT híbrido. O batch traz o histórico e os eventos representam atualizações. Na Bronze eu preservo o dado bruto e cada execução. Na Silver eu padronizo tipos, removo duplicidades e integro chaves e metas. Depois eu executo doze controles automáticos. Somente quando todos passam eu publico a Gold. Se a qualidade falhar, a execução é interrompida antes que um dado inconsistente chegue aos relatórios.",
    )
    slides.append(slide)

    # 5 — Camadas
    slide = prs.slides.add_slide(blank)
    _background(slide)
    _header(slide, "4. O papel de cada camada", "A arquitetura medalhão aumenta gradualmente a confiança no dado")
    _card(slide, 0.62, 1.55, 3.82, 4.78, "BRONZE · preservar", "Dados brutos\nMetadados de ingestão\nHistórico append-only\nBatch e streaming", ORANGE, 18)
    _card(slide, 4.76, 1.55, 3.82, 4.78, "SILVER · confiar", "Tipos padronizados\nNulos e duplicidade\nChaves validadas\nIndicador × meta", TEAL, 18)
    _card(slide, 8.9, 1.55, 3.82, 4.78, "GOLD · decidir", "Indicador municipal\nMeta × resultado\nEvolução temporal\nBrasil, UF e município", NAVY, 18)
    _notes(
        slide,
        "2:10–2:40",
        "Eu organizei a solução na arquitetura medalhão. A Bronze prioriza rastreabilidade, a Silver transforma o bruto em informação confiável e a Gold entrega indicador municipal, comparação entre meta e resultado e evolução temporal. Parquet no ambiente local e BigQuery no analítico formam um lakehouse pragmático: histórico preservado e consumo governado.",
    )
    slides.append(slide)

    # 6 — Resultado nacional
    slide = prs.slides.add_slide(blank)
    _background(slide)
    _header(slide, "5. O que a Gold mostra: evolução nacional", "Taxa média entre municípios · 2023–2024")
    series = brasil.get("taxa_media_por_ano", {"2023": 60.47, "2024": 63.17})
    chart_data = CategoryChartData()
    chart_data.categories = list(series.keys())
    chart_data.add_series("Taxa média (%)", tuple(series.values()))
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.42), Inches(7.4), Inches(5.25), chart_data
    ).chart
    chart.has_legend = False
    chart.value_axis.minimum_scale = 0
    chart.value_axis.maximum_scale = 100
    chart.value_axis.has_major_gridlines = True
    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.number_format = '0.00"%"'
    plot.series[0].format.fill.solid()
    plot.series[0].format.fill.fore_color.rgb = TEAL
    _metric(slide, 8.28, 1.62, 4.45, f"+{_pt_decimal(brasil.get('delta_pp_vs_primeiro_ano', 2.7))} p.p.", "evolução em um ano", TEAL)
    _metric(slide, 8.28, 3.35, 4.45, f"{int(brasil.get('n_municipios_ultimo', 5516)):,}".replace(',', '.'), "municípios analisados em 2024", BLUE)
    _metric(slide, 8.28, 5.08, 4.45, f"{_pt_decimal(municipio.get('pct_atingiu_meta', 53.3))}%", "dos municípios atingiram a meta", ORANGE)
    _notes(
        slide,
        "2:40–3:20",
        "A partir da Gold, eu obtive uma leitura nacional direta. A média municipal passou de 60,47 por cento em 2023 para 63,17 por cento em 2024, avanço de 2,7 pontos percentuais. Em 2024 a base cobre 5.516 municípios e 53,3 por cento deles atingiram a meta de referência. Assim, eu transformo milhares de linhas em informação executiva pronta para decisão.",
    )
    slides.append(slide)

    # 7 — Desigualdade
    slide = prs.slides.add_slide(blank)
    _background(slide)
    _header(slide, "6. O que a Gold mostra: desigualdade territorial", f"Estados com menores e maiores taxas médias · {uf.get('ano', 2024)}")
    low = uf.get("menor_taxa", [])
    high = uf.get("maior_taxa", [])
    selected = low + high
    labels = [item["sigla_uf"] for item in selected]
    values = [item["pct"] for item in selected]
    chart_data = CategoryChartData()
    chart_data.categories = labels
    chart_data.add_series("Taxa média (%)", tuple(values))
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.55), Inches(1.45), Inches(8.15), Inches(5.25), chart_data
    ).chart
    chart.has_legend = False
    chart.value_axis.minimum_scale = 0
    chart.value_axis.maximum_scale = 100
    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.number_format = '0.00"%"'
    for index, point in enumerate(plot.series[0].points):
        point.format.fill.solid()
        point.format.fill.fore_color.rgb = RED if index < len(low) else TEAL
    spread = max(values) - min(values) if values else 0
    _card(
        slide,
        9.02,
        1.65,
        3.7,
        4.7,
        "Leitura para a gestão",
        f"Amplitude: {_pt_decimal(spread)} p.p.\n\nMesma política, realidades muito diferentes.\n\nA prioridade territorial fica visível.",
        ORANGE,
        18,
    )
    _notes(
        slide,
        "3:20–3:55",
        f"Eu também usei a Gold para evidenciar desigualdades territoriais. Entre os estados exibidos, a amplitude chega a {_pt_decimal(spread)} pontos percentuais. Essa visão permite sair da média nacional e identificar onde a intervenção educacional precisa ser priorizada.",
    )
    slides.append(slide)

    # 8 — Confiabilidade e custo
    slide = prs.slides.add_slide(blank)
    _background(slide)
    _header(slide, "7. Como a solução permanece confiável e eficiente", "Qualidade, cloud e FinOps incorporados ao desenho")
    _metric(slide, 0.65, 1.5, 3.75, "12/12", "regras de qualidade aprovadas", GREEN)
    _metric(slide, 4.79, 1.5, 3.75, "3", "datasets BigQuery: Bronze, Silver e Gold", BLUE)
    _metric(slide, 8.93, 1.5, 3.75, "272 MB", "estimativa total do dry-run cloud", ORANGE)
    _card(slide, 0.65, 3.55, 3.75, 2.25, "Governança", "Duplicidade · nulos · FKs\nProveniência de metas\nGold bloqueada em falha", GREEN, 15)
    _card(slide, 4.79, 3.55, 3.75, 2.25, "Escalabilidade", "BigQuery serverless\nPartição por ano\nClustering territorial", BLUE, 15)
    _card(slide, 8.93, 3.55, 3.75, 2.25, "FinOps", "Limite de bytes por job\nAmostra oficial no local\nSem cluster ocioso", ORANGE, 15)
    _notes(
        slide,
        "3:55–4:25",
        "Eu incorporei qualidade e controle de custo ao desenho. As doze validações passaram. O BigQuery está separado em Bronze, Silver e Gold, e o dry-run estimou cerca de 272 megabytes sem criar recursos. No FinOps eu informo o consumo, otimizo com partições e clustering e opero com limite de bytes por job, reduzindo o risco de gastos acidentais.",
    )
    slides.append(slide)

    # 9 — Valor e encerramento
    slide = prs.slides.add_slide(blank)
    _background(slide, NAVY)
    _text(slide, "8. O valor entregue", 0.65, 0.48, 12.0, 0.56, 30, True, WHITE)
    _text(slide, "Uma base confiável para decisão hoje e inteligência amanhã", 0.65, 1.08, 12.0, 0.4, 15, False, RGBColor(0xC9, 0xE2, 0xE8))
    _card(slide, 0.65, 1.82, 3.75, 3.3, "GESTÃO", "Priorizar territórios\nacompanhar metas\nmedir evolução", TEAL, 19)
    _card(slide, 4.79, 1.82, 3.75, 3.3, "ANÁLISE", "Estudar desigualdade\ncomparar resultados\ncriar dashboards", BLUE, 19)
    _card(slide, 8.93, 1.82, 3.75, 3.3, "POTENCIAL DE IA", "Prever indicadores\nidentificar vulnerabilidade\napoiar políticas públicas", ORANGE, 18)
    _text(slide, "Dados integrados → evidência → ação educacional", 0.65, 5.72, 12.0, 0.62, 26, True, WHITE, PP_ALIGN.CENTER)
    _text(slide, "Obrigado.", 0.65, 6.48, 12.0, 0.38, 17, False, RGBColor(0xC9, 0xE2, 0xE8), PP_ALIGN.CENTER)
    _notes(
        slide,
        "4:25–4:55",
        "Com isso, eu entrego uma base confiável para priorizar territórios, acompanhar metas e estudar desigualdades. A Gold também pode apoiar modelos preditivos e análises de vulnerabilidade, sempre com governança e preferência por dados agregados. O valor final é transformar dados integrados em ação educacional. Obrigado.",
    )
    slides.append(slide)

    total = len(slides)
    for index, slide in enumerate(slides, 1):
        if index not in (1, total):
            _footer(slide, index, total)

    md = ROOT / "docs" / "APRESENTACAO_SLIDES.md"
    md.write_text(
        "\n".join(
            [
                "# Apresentação do vídeo — Tech Challenge Fase 2",
                "",
                "Arquivo: [`Apresentacao_Tech_Challenge_Fase2_Alfabetiza.pptx`](Apresentacao_Tech_Challenge_Fase2_Alfabetiza.pptx)",
                "",
                "## Sequência didática — 9 slides / aproximadamente 4min55s",
                "",
                "1. Capa e objetivo — 15s",
                "2. Problema de negócio — 35s",
                "3. Sete entidades oficiais — 30s",
                "4. Funcionamento da pipeline — 50s",
                "5. Papel das camadas — 30s",
                "6. Resultado nacional — 40s",
                "7. Desigualdade territorial — 35s",
                "8. Qualidade, cloud e FinOps — 30s",
                "9. Valor, potencial de IA e encerramento — 30s",
                "",
                "Cada slide contém notas do apresentador com tempo e fala sugerida.",
                "",
                "## Regenerar",
                "",
                "```powershell",
                "python -m pipelines.reports.generate_summary",
                "python scripts/generate_apresentacao_pptx.py",
                "```",
            ]
        ),
        encoding="utf-8",
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    return OUT


if __name__ == "__main__":
    print(f"Salvo: {build()}")
