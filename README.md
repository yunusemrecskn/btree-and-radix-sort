<div align="center">

# 🌳 Database Indexing: B-tree, Red-Black Tree & Radix Sort

**B-tree insert/search/range queries, bulk loading with radix sort, compared against a red-black tree index.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?style=for-the-badge) ![Algorithm Analysis](https://img.shields.io/badge/Algorithm%20Analysis-8250df?style=for-the-badge) ![2026](https://img.shields.io/badge/2026-2ea44f?style=for-the-badge)

</div>

---

## 📖 Overview

A small database-indexing lab: B-tree search, insertion with node splits and range queries, plus **bulk loading** of a B-tree from keys sorted with LSD radix sort. The B-tree is benchmarked against a red-black tree index for build time, lookup time and tree height.

## ✨ Features

- B-tree search and insert (with node splits), checked by an invariant validator
- LSD radix sort built on counting sort by digit (no `sorted()`)
- Bottom-up bulk loading vs. one-by-one insertion; red-black tree baseline
- Search benchmarks with hit / miss queries, plots and analysis in `report.pdf`

## 🚀 Getting Started

```bash
pip install matplotlib
python project2.py
```

## 📁 Project Structure

```text
btree-and-radix-sort/
├── project2.py
└── report.pdf
```

## 🎓 Context

Project 2 — Algorithm Analysis, Fatih Sultan Mehmet Vakıf University, November 2026. Template provided by the course; the TODO parts are my implementation.

---

<div align="center">

Made by **[Yunus Emre Coşkun](https://github.com/yunusemrecskn)** · Computer Engineering @ Fatih Sultan Mehmet Vakıf University

</div>
