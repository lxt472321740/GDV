# Generalize, Diagnose, and Validate (GDV): Towards Reliable Skill Evolution for GUI Agents

[![Paper](https://img.shields.io/badge/Paper-CVPR%20Format-b31b1b.svg)](#citation)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-green.svg)](#installation)

Official implementation of **Generalize, Diagnose, and Validate (GDV)**, a training-free framework for reliable skill evolution in GUI agents across mobile and desktop environments.

<p align="center">
  <img src="assets/Figure_1.png" width="95%" alt="Motivation of GDV"/>
</p>

## Overview

GUI agents can continually refine procedural knowledge from execution experience, yet single-trajectory revisions that fix one task often impair previously successful tasks sharing visually similar interfaces. **GDV** resolves this tension through three complementary mechanisms while keeping backbone parameters frozen:

1. **Hierarchical Knowledge Generalization (HKG)**: Assigns each editable rule to `task-specific`, `application-specific`, or `cross-application` scope based on cross-trajectory consistency and diversity evidence.
2. **Multi-Trajectory Failure Diagnosis (MTFD)**: Aligns screenshots, accessibility trees, executed actions, and skill version diffs across attempts to separate persistent procedural defects from non-adherence and transient UI disruptions.
3. **Regression-Aware Validation (RAV)**: Screens potentially affected historical tasks via state overlap and performs paired regression replay (with iterative scope narrowing and $\mathcal{B}^+$ baseline caching) before committing updates.

<p align="center">
  <img src="assets/Figure_2.png" width="95%" alt="GDV Framework Overview"/>
</p>

## Main Results

Comparison across **MobileWorld**, **AndroidWorld**, and **OSWorld-Verified** on Task Success Rate ($\mathrm{SR}$ $\uparrow$), Transfer Success Rate ($\mathrm{TSR}$ $\uparrow$), and Regression Rate ($\mathrm{RR}$ $\downarrow$):

| Method | MobileWorld SR | MobileWorld TSR | MobileWorld RR | AndroidWorld SR | AndroidWorld TSR | AndroidWorld RR | OSWorld-Verified SR | OSWorld-Verified TSR | OSWorld-Verified RR |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Base | 29.5 | 28.7 | 1.3 | 55.2 | 51.6 | 1.5 | 46.7 | 41.3 | 1.2 |
| Reflexion | 32.2 | 27.5 | 11.1 | 57.5 | 53.2 | 8.7 | 49.3 | 45.5 | 10.5 |
| AWM | 33.7 | 31.5 | 3.7 | 58.5 | 57.3 | 3.7 | 50.5 | 48.1 | 3.3 |
| MMSkills | 32.6 | 31.1 | 5.7 | 58.5 | 56.1 | 4.3 | 25.4 | 23.1 | 3.8 |
| SkillOpt | 36.1 | 33.3 | 6.7 | 60.2 | 58.5 | 5.7 | 53.8 | 51.3 | 6.7 |
| EvoSkill-GUI | 37.1 | 35.3 | 11.1 | 61.2 | 60.5 | 9.9 | 54.8 | 53.1 | 3.7 |
| **GDV (Ours)** | **40.7** | **38.5** | **3.3** | **65.8** | **63.1** | **2.5** | **58.5** | **57.1** | **3.5** |

## Repository Structure

```text
GDV/
├── assets/                  # Paper figures (Figure 1 & Figure 2)
├── configs/
│   └── gdv_default.yaml     # Default hyperparameters (eta, m, K, gamma, epsilon)
├── gdv/
│   ├── __init__.py
│   ├── generalization.py    # Hierarchical Knowledge Generalization (HKG)
│   ├── diagnosis.py         # Multi-Trajectory Failure Diagnosis (MTFD)
│   ├── validation.py        # Regression-Aware Validation (RAV) & narrowing
│   ├── skill_store.py       # Structured skill packages, snapshots, and rule diffs
│   ├── prompts.py           # Structured prompt templates (Appendix G)
│   ├── metrics.py           # SR, TSR, RR, and FAA metric implementations
│   └── pipeline.py          # End-to-end GDV evolution loop (Algorithm 1)
├── scripts/
│   └── run_eval.sh          # Evaluation entry script
├── tests/
│   └── test_gdv_core.py     # Unit tests for HKG, MTFD, RAV, and Algorithm 1
├── requirements.txt
└── README.md
```

## Installation

```bash
git clone https://github.com/lxt472321740/GDV.git
cd GDV
conda create -n gdv python=3.10 -y
conda activate gdv
pip install -r requirements.txt
```

## Quick Start

```bash
# Run unit tests to verify core GDV modules
python -m unittest discover -s tests -v

# Run GDV evolution with default configuration
bash scripts/run_eval.sh mobileworld configs/gdv_default.yaml
```

## Citation

```bibtex
@article{liu2026gdv,
  title={Generalize, Diagnose, and Validate: Towards Reliable Skill Evolution for GUI Agents},
  author={Liu, Xueting},
  year={2026}
}
```

## Acknowledgements

This codebase builds upon the structured GUI skill package design of [EvoSkill-GUI](https://arxiv.org/abs/2609.17653) and evaluates on [MobileWorld](https://arxiv.org/abs/2512.19432), [AndroidWorld](https://arxiv.org/abs/2405.14573), and [OSWorld](https://arxiv.org/abs/2404.07972). We thank the authors for releasing their benchmarks and frameworks.
