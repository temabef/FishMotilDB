# FishMotilDB Development Roadmap

This document tracks our development progress, achievements, and future ambitions for the FishMotilDB project. It serves as a living document to guide our priorities as the database scales.

## 📊 Current Status

- **Total Papers Processed:** 4
- **Total Curves Extracted:** 16
- **Current Version:** v2.0 (Vanilla JS Architecture)

---

## ✅ Completed (Phase 1 & 2)

### 1. The Core Database Engine
- Designed a rigorous, extensible JSON schema (`curve_schema.json`) to standardise fish sperm motility data globally.
- Built an automated Python pipeline (`csv_to_json.py`) that converts raw WebPlotDigitizer CSV data into structured JSON files.
- Integrated automated metadata scraping from the EuropePMC API so curators never have to type author names or DOIs manually.
- Established dynamic treatment categories (`control`, `cryoprotectant`, `extender`, `disease_model`, etc.).

### 2. Premium Web Architecture (v2.0)
- Upgraded the initial Streamlit prototype to a stunning, lightning-fast **Vanilla JavaScript** frontend.
- Implemented a "glassmorphic" design language with dark mode, interactive Chart.js line graphs, and responsive sidebars.
- Engineered a zero-dependency local hosting solution (`build_db.py` + `http.server`) to bypass IT installation restrictions on work computers.

### 3. AI-Assisted Curation Workflow
- Created a seamless standard operating procedure (`AI_WORKFLOW.md`) where the human handles visual data extraction and the AI automates database injection, error handling, and schema upgrades.

---

## 🚀 Future Horizons (Phase 3+)

### 1. The Meta-Analysis Engine
*Target: 20-30+ Curves*
Once the database reaches critical mass, we will introduce a "Meta-Analysis Mode." Users will be able to select multiple treatments across entirely different papers and automatically generate statistical comparisons (e.g., comparing the decay half-life of 10% DMSO vs 5% Methanol across all published zebrafish studies).

### 2. Predictive Modeling (Machine Learning)
*Target: 100+ Curves*
By leveraging our structured dataset, we plan to implement a predictive algorithm. A researcher could input a hypothetical cryoprotectant mixture, and the AI will mathematically predict and draw the motility decline curve before the experiment is even conducted in the lab.

### 3. Public Deployment & Vercel Hosting
Because our v2.0 architecture is entirely static HTML/JS/CSS, we will deploy the final application to **Vercel's Hobby Tier**. This guarantees massive bandwidth, zero maintenance costs, and a permanent, highly accessible home for the global research community to query the data.
