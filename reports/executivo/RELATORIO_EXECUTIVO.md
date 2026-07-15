# Relatório executivo — Indicador Criança Alfabetizada

Gerado em: `2026-07-15T01:19:01.628549+00:00` (UTC)

## Visão nacional

- **Último ano:** 2024
- **Taxa média municipal:** 63.17%
- **Municípios na base:** 5.516
- **Atingiram a meta (trajetória):** 2.940
- **Meta de referência:** 59.9%
- **Gap meta × resultado:** 3.27 p.p.
- **Evolução vs primeiro ano:** 2.7 p.p.

### Série

| Ano | Taxa média (%) |
|-----|----------------|
| 2023 | 60.47 |
| 2024 | 63.17 |

## Destaques territoriais (UF)

### Maior desafio

- **BA:** 36.56% (gap -6.84 p.p.)
- **SE:** 36.91% (gap -1.39 p.p.)
- **RN:** 42.53% (gap -1.27 p.p.)

### Maior desempenho

- **ES:** 78.62% (gap 8.72 p.p.)
- **GO:** 80.26% (gap 11.36 p.p.)
- **CE:** 90.29% (gap 10.29 p.p.)

## Municípios

- Linhas no último ano: **5516**
- Mediana da taxa: **64.28%**
- % que atingiu meta: **53.3%**

## Pipeline e qualidade

- Fonte: `raw`
- Latência: **1.330178** s
- Streaming: `True`
- Qualidade: **OK**

- Checks: 12 · falhas: 0

## Como reproduzir

```powershell
python -m pipelines.run_pipeline --fonte raw --with-streaming
python -m pipelines.reports.generate_summary
```

Artefatos: `reports/gold_preview/`, `reports/executivo/`, `reports/cloud_evidence/`.
