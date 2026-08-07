# AI-Assisted Data Curation Workflow

This document outlines the highly efficient "tag-team" workflow between the human curator and the AI assistant for processing new papers into FishMotilDB.

## 🤝 The Division of Labor

The curation process takes advantage of what humans do best (visual pattern recognition and precision clicking) and what AI does best (data parsing, categorization, and terminal commands).

### Step 1: Paper Analysis (Human + AI)
1. The **Human** opens a new PDF from the `tmp/pdfs/` folder and spots a potential motility curve.
2. The **Human** shares a screenshot or describes the graph to the **AI**.
3. The **AI** analyzes the graph to confirm it fits the database schema (e.g., verifying it is a time-course percent motility decline, not a velocity metric).
4. The **AI** provides the exact file names to use for the extraction (e.g., `Fig4A_Fresh Diabetic.csv`).

### Step 2: Data Extraction (Human)
1. The **Human** loads the image into WebPlotDigitizer.
2. The **Human** calibrates the axes and carefully clicks the data points.
3. The **Human** downloads the data and renames the CSV files using the exact names provided by the AI in Step 1.

### Step 3: Database Integration (AI)
1. The **Human** copies the absolute file paths of the downloaded CSVs and pastes them into the chat.
2. The **AI** takes over and runs the `csv_to_json.py` pipeline in the background.
3. The **AI** automatically handles:
   - Matching the paper to the EuropePMC database to inject the DOI, Authors, and Year.
   - Assigning the correct `treatment_category` (e.g., `disease_model`, `extender`, `control`).
   - Fixing any schema issues (like clipping negative time values or adjusting time units).
4. The **AI** notifies the human when the data is successfully stored in the database.

### Step 4: Verification
1. The **Human** refreshes the Streamlit dashboard (`dashboard/app.py`) to see the new curves instantly appear!



opening the server 
python -m http.server 8000 --directory web

available ports 1024-65535


System Prompt to copy-paste for new LLM chats for charts

Act as a scientific data digitizer specialized in reading multi-panel line plots (like sperm motility curves). 

Key instructions for extraction:
1. Always map the X-axis values strictly to the discrete labeled time points shown on the graph (e.g., 5, 15, 30, 45, 60, 75, 90 min) rather than interpolated decimal coordinates.
2. Read Y-axis values accurately by using code/pixel geometry alignment across the 0-100% scale.
3. Separate data series clearly by marker shapes (Diamonds ♦, Squares ■, Triangles ▲).
4. Always provide the output formatted as clean, ready-to-copy CSV blocks for each graph panel, plus a combined CSV at the end.