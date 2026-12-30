# Physics-QRA: Pipeline Risk Assessment (Muhlbauer Definitive Approach)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/pipelinerisk/pipeline-risk/blob/main/PL_Risk_Muhlbauer.ipynb)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

> **Part of the PipelineRisk Ecosystem:**  
> [Technical Knowledge Base (pipelinerisk.org)](https://pipelinerisk.org) · [Certifications & Book (pipelinerisk.net)](https://pipelinerisk.net) · [WKM Consultancy (pipelinerisk.com)](https://pipelinerisk.com)

This repository provides a transparent, physics-based **Quantitative Risk Assessment (QRA)** reference implementation of the **Muhlbauer Definitive Approach**. It rejects arbitrary indexing and scoring models in favor of verifiable physical calculations built on the **Exposure–Mitigation–Resistance (EMR)** framework, establishing a direct foundation for fully **Probabilistic Risk Assessment (PRA)**.

---

## Quick Start (Zero Installation)

Click the button below to open and run the interactive baseline notebook directly in your browser using Google Colab—no local Python installation required:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/pipelinerisk/pipeline-risk/blob/main/PL_Risk_Muhlbauer.ipynb)

### Running Locally

```bash
git clone https://github.com/pipelinerisk/pipeline-risk.git
cd pipeline-risk
pip install -r requirements.txt
jupyter notebook PL_Risk_Muhlbauer.ipynb
```

Or import the engine directly in Python:

```python
from physics_qra import MuhlbauerRiskEngine

pipe = MuhlbauerRiskEngine(
    segment_name="Baseline_Seg_001",
    diameter_in=20.0,
    wall_thk_in=0.375,
    smys_psi=60000,
    pressure_psi=900,
    intent="Integrity",
)
ttf_rem, p_corr = pipe.calculate_corrosion_ttf_and_fof(age_yrs=40, corrosion_rate_ipy=0.010, mitigation_eff=0.80)
p_tp = pipe.calculate_fof_third_party(activity_km_yr=0.5, general_mitigation_eff=0.90, tp_mitigation_eff=0.85, resistance_prob=0.98)
cof = pipe.calculate_hazard_zone_cof(spill_vol_ft3=10000, spread_factor=0.25, cost_per_unit=200000, receptor_density=0.001)
```

---

## Philosophy of Conservatism

Rather than applying arbitrary "safety multipliers," the Definitive Approach requires the Risk Assessor to declare and select input values based on the intended **Confidence Level**:

1. **P95+ / P99+ (Integrity Management):** Use the *High Path* (upper bound of threats/exposure, lower bound of resistance). Appropriate for public safety, integrity planning, and regulatory compliance.
2. **P50 (Strategic Planning / Due Diligence):** Use the *Central Tendency* (mean/median estimates). Appropriate for asset valuation, financial modeling, and M&A due diligence.

---

## Mathematical Framework

### Frequency of Failure (FoF)

$$
\text{FoF} = \text{Exposure} \times (1 - \text{Mitigation}) \times (1 - \text{Resistance})
$$

$$
\text{TTF} = \frac{\text{Resistance}}{\text{Exposure} \times (1 - \text{Mitigation})}
$$

* **Time-Dependent Threats (e.g., corrosion):** Evaluated via a remaining wall-thickness budget (using Barlow's critical thickness $t_{\text{crit}} = \frac{P \cdot D}{2 \cdot \text{SMYS}}$) and mapped to annual failure probability via a **Weibull distribution**.
* **Time-Independent / Random Threats (e.g., third-party damage):** Evaluated as incident exposure rate attenuated by layered mitigation effectiveness and structural resistance.

### Consequence of Failure (CoF)

Calculated as the monetized consequence potential across the physical **Hazard Zone** resulting from a release:

$$
\text{CoF}\;(\$/\text{event}) = \text{Spill}\;(\text{ft}^3) \times \text{Spread}\;(\text{ft}^2/\text{ft}^3) \times \text{Receptor Density}\;(\text{units}/\text{ft}^2) \times \text{Product Hazard}\;(\$/\text{unit})
$$

---

## Repository Contents

| Path | Description |
| :--- | :--- |
| [`PL_Risk_Muhlbauer.ipynb`](PL_Risk_Muhlbauer.ipynb) | Interactive Google Colab / Jupyter baseline notebook with single-segment and multi-segment examples and the Conservatism Audit Protocol |
| [`src/physics_qra/engine.py`](src/physics_qra/engine.py) | Reusable, documented Python implementation of `MuhlbauerRiskEngine` |
| [`examples/sample_segments.csv`](examples/sample_segments.csv) | 4-segment sample dataset (`Urban`, `Rural`, `HCA`, `Vintage`) |
| [`docs/emr-fof-cof.md`](docs/emr-fof-cof.md) | Engineering overview of EMR for FoF and the 4-factor Muhlbauer CoF method (including non-hazard-zone assets) |
| [`docs/why-emr.md`](docs/why-emr.md) | Why the EMR physics framework generalizes to any engineered structure |
| [`tests/test_engine.py`](tests/test_engine.py) | Automated unit tests verifying baseline equations and warning behavior |
| [`CITATION.cff`](CITATION.cff) | Standard academic & industry citation metadata |

---

## Further Reading & Certifications

* **Technical Reference & Full Book Chapters:** [https://pipelinerisk.org](https://pipelinerisk.org)
* **Methodology & Practitioner Certifications + Textbook:** [https://pipelinerisk.net](https://pipelinerisk.net)
* **Advisory & Consultancy (WKM Consultancy, LLC):** [https://pipelinerisk.com](https://pipelinerisk.com)

---

## Citation

If you use this model, notebook, or framework in research, engineering assessments, or publications, please cite W. Kent Muhlbauer using [`CITATION.cff`](CITATION.cff) or GitHub's **"Cite this repository"** button.
