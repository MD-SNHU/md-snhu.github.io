# CS-499 ePortfolio

Michael Daniel
CS-499 Computer Science Capstone, Southern New Hampshire University

**Live site: https://md-snhu.github.io/**

This repository holds my capstone ePortfolio. It contains three enhancements built from two artifacts from earlier courses in the program. Each enhancement focuses on a different category, with its starting version kept alongside the enhanced version so the changes can be compared directly.

## The three enhancements

| | Artifact | Category | Starting Point |
|---|---|---|---|
| One | Grazioso Salvare Dashboard | Software Design and Engineering | CS-340 |
| Two | Course Planner | Algorithms and Data Structures | CS-300 |
| Three | Grazioso Salvare Dashboard | Databases | Enhancement One |

Enhancement Three starts from the *enhanced* Enhancement One code rather than the
CS-340 original. The
`enhancement-3-databases/original/` folder is the same as
`enhancement-1-software-design/enhanced/`.

## Repository layout

```text
index.html                          Self-assessment and home page
code-review.html                    Code review
software-design.html                Enhancement One
algorithms.html                     Enhancement Two
databases.html                      Enhancement Three
style.css                           Shared stylesheet

enhancement-1-software-design/
  original/                         CS-340 notebook and CRUD module
  enhanced/                         Dash package, tests, MongoDB Docker Compose setup
enhancement-2-algorithms/
  original/                         CS-300 original program
  enhanced/                         CSV Catalog, custom hash table, benchmark
enhancement-3-databases/
  original/                         Copy of Enhancement One enhanced
  enhanced/                         Read-only reader, index and user scripts

narratives/                         Three enhancement narratives (MD and DOCX)
self-assessment/                    Professional self-assessment (MD and DOCX)
assets/screenshots/                 Screenshots used in the Key Changes sections (WebP for the site, full-resolution PNGs)
```

## Running the artifacts

Each enhancement has its own README with setup and usage instructions:

- [Enhancement One](enhancement-1-software-design/enhanced/README.md) — Python,
  Dash, MongoDB, Docker Compose
- [Enhancement Two](enhancement-2-algorithms/README.md) — C++17, any standard
  compiler
- [Enhancement Three](enhancement-3-databases/enhanced/README.md) — Python, Dash,
  MongoDB with an index script and a least-privilege user script

Both dashboard enhancements need a running MongoDB instance and read their credentials
from environment variables.

## Key Changes

The site highlights the main changes from each enhancement with screenshots, including several before-and-after comparisons. Additional benchmark and database evidence is included in the repository:

- `enhancement-2-algorithms/enhanced/evidence/` — benchmark output
- `enhancement-3-databases/enhanced/evidence/` — MongoDB explain output before and
  after indexing, and the least-privilege permission test

