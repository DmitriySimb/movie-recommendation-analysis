# MovieLens Analytics

Exploratory analytics and lightweight recommendation-oriented research project
built on top of the MovieLens dataset.

The project combines:

- reusable analytical Python classes,
- exploratory data analysis,
- user-behavior analysis,
- IMDb metadata enrichment,
- text-tag analysis,
- statistical summaries,
- visualization notebooks,
- and automated tests.

Originally created as part of a Data Science training program, the repository
was later refactored into a cleaner portfolio-oriented analytical package.

[Русская версия README](README_RUS.md)

---

## Project Goals

This project explores several layers of movie-related data:

- movie metadata,
- user ratings,
- user-generated tags,
- IMDb-derived financial and production metadata.

The repository focuses on practical exploratory analysis rather than machine
learning model training.

Key analytical directions include:

- genre distribution analysis;
- release-year trends;
- user activity patterns;
- controversial and highly rated movies;
- tag semantics and sparsity;
- profitability vs production budget;
- runtime and release strategy analysis;
- user similarity via Jaccard coefficient.

---

## Features

### Movies analytics

The `Movies` class provides:

- release-year distributions;
- genre statistics;
- multi-genre movie analysis;
- genre trends by year.

### Ratings analytics

The `Ratings` module analyzes both movies and users.

#### Movie-focused analytics

- rating distributions;
- top-rated movies;
- controversial movies by variance;
- monthly and yearly activity trends;
- most-rated movies.

#### User-focused analytics

- user activity analysis;
- average and median user ratings;
- controversial users;
- activity grouping.

### Tags analytics

The `Tags` class adds lightweight NLP-style analysis:

- most popular tags;
- longest and most wordy tags;
- tag overlap analysis;
- active tagging users;
- user similarity by tagged movies.

### IMDb enrichment (`Links`)

The `Links` workflow connects MovieLens ids with IMDb-derived metadata.

Supported analytics include:

- top directors;
- production countries;
- budgets and profitability;
- runtime analysis;
- opening-weekend analysis;
- release-date analysis;
- cost-per-minute calculations.

IMDb data can be cached locally to avoid repeated requests.

---

## Engineering Notes

The repository was intentionally structured as a reusable analytical package
instead of a single monolithic notebook.

Main engineering decisions:

- modular package architecture;
- separation of movie/user/tag logic;
- reusable analytical APIs;
- deterministic local tests;
- cached IMDb parsing workflow;
- notebook separated from core logic;
- lightweight dependency footprint.

The project avoids hiding logic inside pandas pipelines and instead implements
most analytical operations explicitly in Python classes for transparency and
testability.

---

## Repository Structure

```text
movielens/
├── movielens/              # Core analytical package
│   ├── movies.py
│   ├── ratings.py
│   ├── rating_movies.py
│   ├── rating_users.py
│   ├── tags.py
│   └── links.py
│
├── tests/                  # Unit tests
│   ├── test_movies.py
│   ├── test_ratings.py
│   ├── test_tags.py
│   └── test_links.py
│
├── notebooks/              # Exploratory analytical notebook
├── data/                   # Dataset files and cached IMDb data
├── requirements.txt
└── README.md
```

---

## Analytical Notebook

The repository includes a research-style Jupyter notebook with:

- exploratory analysis;
- charts and visualizations;
- interpretation of rating distributions;
- user-behavior analysis;
- tag analysis;
- IMDb financial analysis;
- discussion of sample limitations.

The notebook intentionally focuses on interpretation and analytical reasoning
instead of only displaying raw statistics.

---

## Main Observations From The Dataset

Some recurring patterns discovered during the analysis:

- Drama and Comedy dominate the sample;
- user ratings are heavily skewed toward positive values;
- user activity is highly uneven;
- tags behave more like lightweight comments than strict categories;
- high production budget does not guarantee high profitability;
- user-tag similarity is extremely sparse.

---

## Dataset Source

MovieLens datasets are provided by GroupLens Research:

[Web link](https://grouplens.org/datasets/movielens/)

IMDb-derived fields were used only for educational and analytical purposes.
