# FishMotilDB Development Roadmap

This document tracks our development progress, achievements, and future ambitions for the FishMotilDB project. It serves as a living document to guide our priorities as the database scales.

## 📊 Current Status

- **Total Papers Processed:** 88
- **Total Curves Extracted:** 654
- **Current Version:** v2.0 (Vanilla JS Architecture)

---

## 🐟 Species Roadmap

To prove the robustness of the architecture, we are systematically expanding across diverse fish taxa with unique sperm biology:
1. **Zebrafish (*Danio rerio*) - DONE:** Proved the concept using a biomedical model organism with rapid (1-2 min) motility decay.
2. **Carp (*Cyprinus carpio*) - DONE:** Successfully hit our 50-curve milestone! Proved the architecture handles advanced temporal scales (days/hours) and complex cryopreservation equilibration toxicity.
3. **Salmonids (e.g., Atlantic Salmon, *Salmo salar*) - IN PROGRESS:** Crucial commercial species. We successfully introduced the first curves for Salmon! Known for highly concentrated sperm and very specific Potassium (K+) inhibition mechanisms.
4. **Sturgeons (*Acipenseridae*) - DONE:** Proved our architecture against non-teleost fish. Amassed over 100 curves!
5. **Catfish (*Siluriformes*) - DONE:** Warm-water aquaculture staples with distinct dilution requirements. Over 70 curves extracted!
6. **Characiformes (e.g., Tambaqui, Pacu) - DONE:** Major South American aquaculture species.
7. **Marine Perciformes (e.g., Gilthead Seabream, European Seabass) - IN PROGRESS:** Hugely important for European and Mediterranean marine aquaculture. We have successfully extracted Seabream and Seabass curves!
8. **Flatfish (e.g., Black Sea Turbot, *Scophthalmus maximus*) - IN PROGRESS:** Highly valuable marine species with unique salinity-dependent activation. We have successfully extracted 6 Turbot curves!
9. **Tilapia (*Cichlidae*) - IN PROGRESS:** Global food-security staples with distinct motility kinetics.
10. **Eels (*Anguillidae*) - DONE:** Fascinating reproductive biology and notoriously challenging artificial reproduction. We have successfully extracted our first Eel curve!
11. **Cod-like Fishes (*Gadiformes*) - IN PROGRESS:** Includes important cold-water marine species like Hake. We have successfully extracted 5 European Hake curves!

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

### 1. The Publication Target (1000 Curves / 100 Papers)
*Target: 1000 Curves & 100 Papers*
We are officially targeting a massive milestone of 1,000 extracted curves across 100 peer-reviewed papers before submitting the FishMotilDB manuscript. This scale will guarantee that the database is the definitive, undisputed global repository for fish sperm kinetics.

### 2. The Meta-Analysis Engine
*Target: Post-Publication*
Once the database reaches critical mass, we will introduce a "Meta-Analysis Mode." Users will be able to select multiple treatments across entirely different papers and automatically generate statistical comparisons (e.g., comparing the decay half-life of 10% DMSO vs 5% Methanol across all published zebrafish studies).

### 2. Predictive Modeling (Machine Learning)
*Target: 100+ Curves*
By leveraging our structured dataset, we plan to implement a predictive algorithm. A researcher could input a hypothetical cryoprotectant mixture, and the AI will mathematically predict and draw the motility decline curve before the experiment is even conducted in the lab.

### 3. Pre-Publication Repository Cleanup
*Target: Pre-Deployment*
Before making the GitHub repository public, we will configure a strict `.gitignore` to hide all internal/proprietary documentation from the public domain. This includes blocking `MANUSCRIPT_NOTES.md`, `ROADMAP.md`, `AI_WORKFLOW.md`, the `docs/assets/digitization_proofs/` directory, and internal Python scripts, ensuring only the `web/` dashboard and `data/raw/` JSONs are published.

### 4. Public Deployment & Vercel Hosting
Because our v2.0 architecture is entirely static HTML/JS/CSS, we will deploy the final application to **Vercel's Hobby Tier**. This guarantees massive bandwidth, zero maintenance costs, and a permanent, highly accessible home for the global research community to query the data.

### 4. Phase 4: FishSpermMorphoDB (Computer Vision & Morphology)
*Target: Post-Publication Expansion*
While Phase 1-3 focus strictly on *kinetic function* (motility decline), Phase 4 will introduce a visual morphological atlas. Research shows that cryopreservation causes highly specific physical defects (e.g., macrocephaly, loose heads, curled/broken tails). Currently, there is a lack of standardization in how these are classified. We will build an AI-powered visual database where researchers can upload microscopy images of thawed sperm, and our custom Machine Learning model will automatically classify and quantify the structural damage, eventually correlating morphological defects mathematically with the kinetic decay curves.
