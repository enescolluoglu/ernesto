# Research references and engineering relevance

The following sources inform the project rationale and future experiments. They are not claims of endorsement, affiliation, reproduced results or identical methodology. Bibliographic details and abstracts checked against the publisher or institutional repository in January 2027.

| Reference | Relevance and boundary |
|---|---|
| Daria Sinitsyna and Konstantin Savenkov (2024). [Comparative Evaluation of Large Language Models for Linguistic Quality Assessment in Machine Translation](https://aclanthology.org/2024.amta-presentations.12/). AMTA presentation. | Motivates comparing systems and human judgments at issue and severity level. ERNESTO does not implement their weighted LLM ensemble or reuse their datasets; its approach is rule-and-embedding based. |
| Markus Freitag, George Foster, David Grangier, Viresh Ratnakar, Qijun Tan and Wolfgang Macherey (2021). [Experts, Errors, and Context: A Large-Scale Study of Human Evaluation for Machine Translation](https://aclanthology.org/2021.tacl-1.87/). TACL 9, 1460–1474. DOI 10.1162/tacl_a_00437. | Professional human error annotations motivate external evaluation and document-context review. ERNESTO uses only a selected binary EN–DE subset for the archived external result; it does not reproduce the paper's ranking results. |
| Nils Reimers and Iryna Gurevych (2020). [Making Monolingual Sentence Embeddings Multilingual using Knowledge Distillation](https://aclanthology.org/2020.emnlp-main.365/). EMNLP, 4512–4525. DOI 10.18653/v1/2020.emnlp-main.365. | Background for multilingual embedding alignment. Cosine similarity in ERNESTO is a candidate signal, not a direct translation adequacy estimator or replication of the paper. |
| Juraj Juraska et al. (2025). [MetricX-25 and GemSpanEval: Google Translate Submissions to the WMT25 Evaluation Shared Task](https://aclanthology.org/2025.wmt-1.70/). WMT. | Contemporary alternatives for quality score and error-span detection; comparison candidates for future evaluation, not integrated in ERNESTO. |
| Sami Ul Haq, Chinonso Cynthia Osuji, Thiago Castro Ferreira, Brian Davis and Sheila Castilho (2025). [Long-context Reference-based MT Quality Estimation](https://aclanthology.org/2025.wmt-1.64/). WMT. | Suggests testing longer contexts and human-judgment scoring separately. Current engine works primarily at segment level. |
| Joss Moorkens (2020). [Translation in the neoliberal era](https://doras.dcu.ie/25319/). In Esperança Bielsa and Dionysios Kapsaskis (eds.), *The Routledge Handbook of Translation and Globalisation*, 323–336. | Critical account of translation labour and technology adoption. It motivates transparent review, avoiding individual productivity rankings, preserving originals and reviewer autonomy. These are design choices; no empirical labour-impact evaluation has been conducted. |

## Critical translation studies perspective

The human review design is informed by the view that translation technology should distribute decision-making power responsibly and avoid reducing linguistic work to throughput. Future work should examine who defines quality, unpaid correction effort, false-alert burdens, ownership of translation data and meaningful worker participation. A critical or socialist perspective is a research orientation here, separate from the empirical results of the detection experiments.

## Technical documentation

See [technical checkpoint](TECHNICAL_CHECKPOINT_V097.md) for OASIS, gettext, TMX and other file-format implementation references. The [pinned model card](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/tree/e8f8c211226b894fcb81acc59f3b34ba3efd5f42) identifies the external model and declared license. The paper references above are retained in research documentation; they are intentionally not displayed in the workspace interface.
