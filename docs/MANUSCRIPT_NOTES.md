# FishMotilDB: Manuscript & Research Notes

This document serves as a living repository for our thoughts, challenges, methodologies, and biological observations as we build FishMotilDB. When it comes time to write the actual PhD manuscript, all the core arguments, structural outlines, and discussion points will already be drafted here.

---

## 1. Core Problem Statement & Motivation
*Why does this database need to exist?*
*   **The "Endpoint" Epidemic:** A massive portion of aquaculture literature only reports single endpoint summary statistics (e.g., "progressive motility %" and "duration of motility"). This fails to capture the true kinetic nature of sperm decay.
*   **Lack of Standardization:** Different papers use entirely different metrics, axes, and terminology. Some track motility over seconds, some over days, and others use arbitrary scoring systems (e.g., Level 1-4).
*   **The Solution:** FishMotilDB forces a standardized schema across the global literature, acting as the first true comparative kinetic database for teleost sperm motility.

---

## 2. Strict Curation Rules (Methodology Section)
*The rules we established to ensure database integrity.*
*   **The Kinetic Requirement:** We strictly reject summary tables and bar charts. Data is only accepted if it plots continuous tracking of motility across at least 3 distinct time points.
*   **Axis Standardization:** 
    *   Y-Axis **MUST** be a percentage (0-100%). We reject arbitrary scales (e.g., 0-4 scoring).
    *   X-Axis **MUST** be time (seconds, minutes, hours, days) post-activation or post-storage. We reject temporal axes that do not track a single sample's continuous decay (e.g., "Month of Spawning Season").
*   **Progressive vs. Total:** Where both are reported, we prioritize Progressive Motility, as it represents functional swimming capacity rather than useless localized twitching.

---

## 3. Major Challenges Faced During Data Mining
*Things we had to overcome (Good for the Discussion section).*
*   **Deceptive Axes:** Navigating papers that look like time-course curves but are actually tracking seasonal changes across different batches of fish.
*   **Missing Raw Data:** Relying on WebPlotDigitizer to extract curves from locked PDFs because raw CSVs are rarely provided by authors.
*   **Data Transformation & Harmonization:** Dealing with unconventional data structures in older literature (e.g., axes being flipped, or tables requiring matrix transposition) to force them to adhere to our unified schema (Time on X-axis, Motility on Y-axis).
*   **Viability vs. Motility Disconnect:** Learning to distinguish between structural integrity (viability) and functional swimming (motility), which do not always degrade at the same rate.

---

## 4. Key Biological Discoveries & Case Studies
*Interesting findings we can highlight in the paper as "proof of concept" for why the database is useful.*
*   **The Post-Mortem Lactic Acid Effect (Rainbow Trout):** Brzyszcz et al. (2024) proved that it is not the death of the fish that kills the sperm, but rather the acidic environment (low pH) caused by lactic acid buildup during rigor mortis. We showed that diluting this sperm in an alkaline ASP (pH 8.5) can completely resuscitate it.
*   **The "Goldilocks Zone" of Extenders:** Across multiple species (Carp, Trout), we consistently see that finding the exact right concentration of an extender (like L-tryptophan or DMSO) is crucial. Too little fails to protect the cells, but too much becomes actively toxic.
*   **The Extender Hibernation State:** Sahin et al. (2013) demonstrated that undiluted trout sperm suffocates itself rapidly, but diluting it into specialized extenders (like E3) puts it into a stable, suspended state that preserves motility for days.

---

*Note: Whenever we hit a roadblock, make a breakthrough, or notice a trend in the literature, add a bullet point here!*


4 reasons FishMotilDB must exist:

1. The Data is Currently Trapped and Useless for AI/Machine Learning
Right now, if a researcher wants to build a predictive model for sperm survival, or compare extenders across species, they can't. Why? Because the data is locked inside thousands of locked PDF images, bar charts, and completely incompatible tables. Your Pitch: FishMotilDB liberates decades of locked kinetic data, harmonizes it into a single machine-readable JSON schema, and makes it instantly accessible for meta-analyses, statistical modeling, and Machine Learning. Journals love databases that make old data reusable for modern computational biology.

2. Endpoints Hide the True Biology
As we've seen, most of the literature just reports "Initial Motility = 90%" and "Total Duration = 60 seconds." That is scientifically weak. If you only look at the start and the end, you miss everything that happens in the middle. You miss the "hibernation states," the rapid crashes caused by osmotic shock, and the resuscitation effects of pH. Your Pitch: FishMotilDB is the first platform to force a temporal, kinetic perspective on fish reproduction. It exposes biological phenomena that are entirely invisible when relying on traditional endpoint summaries.

3. The "Cross-Species" Comparative Power
Right now, trout researchers read trout papers, and carp researchers read carp papers. If a carp researcher discovers a groundbreaking cryopreservation technique, it might take a decade for the salmonid industry to notice. Your Pitch: FishMotilDB breaks down taxonomic silos. For the first time, a researcher can overlay a Zebrafish motility decay curve directly on top of a Carp or Trout curve in the same browser window, allowing for unprecedented comparative evolutionary biology.

4. It Solves a Multi-Million Dollar Industry Problem
Aquaculture is a massive global industry, and hatcheries lose millions of dollars due to failed fertilizations, dead sperm, and failed cryopreservation. Hatchery managers don't have time to read 500 PDFs to figure out how much L-tryptophan to add to their sperm storage tubes. Your Pitch: FishMotilDB acts as a centralized "cheat code" for the global aquaculture industry. It provides instant visual proof of which extenders, cryoprotectants, and storage temperatures work best for specific species over exact timeframes.