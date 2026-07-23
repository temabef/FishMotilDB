# Standard Operating Procedure (SOP): Data Extraction for FishMotilDB

**Role**: Virtual Assistant / Data Entry Specialist  
**Goal**: Find scientific papers containing graphs of zebrafish sperm motility, extract the data points from those graphs, and save them in a specific structured format.

---

## 1. Context

We are building **FishMotilDB**, an open-source database of fish sperm motility. When fish sperm is activated by water, it swims very fast but quickly slows down and stops (usually within 1-2 minutes). Scientists plot this decline on a graph: **Time** on the X-axis, and **Motility %** on the Y-axis.

Your job is to digitize these published graphs so we can build a massive, standardized dataset.

---

## 2. Tools You Will Need
1. **Google Scholar** or **PubMed** to find papers.
2. **WebPlotDigitizer** (Free online tool: https://automeris.io/WebPlotDigitizer/) to extract data from graphs.
3. A basic text editor (Notepad, VS Code, or simply Google Sheets if instructed by the project lead) to save the extracted data.

---

## 3. Step-by-Step Instructions

### Step 1: Find Relevant Papers
Go to Google Scholar and use this exact search query:
`"Danio rerio" AND "sperm motility" AND cryopreservation`

*Note: "Danio rerio" is the scientific name for zebrafish.*

### Step 2: Screen the Papers
Open the PDFs of the papers you find. Look through the figures/images in the paper. 

**What you are looking for:**
A graph (usually a line graph or scatter plot) where:
* The **X-axis** is **Time** (usually measured in seconds or minutes).
* The **Y-axis** is **Motility** (usually measured as a percentage, 0% to 100%).

**Skip the paper if:**
* Motility is only shown as a bar chart at a single time point (e.g., just at 10 seconds). We need a *curve* over time.
* The axes are not Time and Motility.

### Step 3: Extract the Data (Digitize the Graph)
Once you find a valid graph, take a high-quality screenshot of the graph.

1. Go to [WebPlotDigitizer](https://automeris.io/WebPlotDigitizer/) and click "Launch Now".
2. Click **File > Load Image** and upload your screenshot.
3. Choose **2D (X-Y) Plot** and click Align Axes.
4. Click 4 points on the image to calibrate it:
   * Point 1: Minimum value on X-axis (e.g., 0)
   * Point 2: Maximum value on X-axis (e.g., 120)
   * Point 3: Minimum value on Y-axis (e.g., 0)
   * Point 4: Maximum value on Y-axis (e.g., 100)
5. Enter the values for the points you just clicked.
6. Now, click exactly on the data points of the curve in the graph. 
   *(If there are multiple curves in one graph, e.g., a "Control" group and a "Treated" group, extract them one at a time).*
7. Click **View Data** on the left menu. You will see two columns of numbers (X values = Time, Y values = Motility).

### Step 4: Format the Output
For every curve you extract, create a new JSON file (or a row in a spreadsheet, depending on your setup) containing the following information.

You will need to pull some metadata from the paper's "Methods" section to fill this out.

**Required Fields to fill:**
* `curve_id`: Create a unique ID (e.g., `danio_rerio_treatmentName_authorYear_001`)
* `treatment_category`: Always `cryoprotectant` for this task.
* `treatment_name`: What chemical was used? (e.g., `DMSO 10%`, or `control`)
* `motility_method`: Usually `CASA` (Computer-Assisted Sperm Analysis) or `visual`. Check the methods section!
* `sperm_state`: Either `fresh` (before freezing) or `post-thaw` (after freezing).
* `time_unit`: Look at the X-axis (`seconds` or `minutes`).
* `time_points`: The X values from WebPlotDigitizer (e.g., `[0, 15, 30, 45, 60]`). *Round to nearest whole number.*
* `motility_pct`: The Y values from WebPlotDigitizer (e.g., `[95.1, 80.2, 50.5, 20.1, 5.0]`).
* `motility_type`: Usually `total` (Total Motility). Sometimes progressive.
* `source_doi`: The DOI link of the paper (e.g., `10.1016/j.aquaculture.2023...`)
* `source_figure`: Which figure in the paper? (e.g., `Figure 2A`)
* `curator`: Your initials/name.

---

## 4. Example Output File

Name the file something like: `danio_rerio_control_smith2024_001.json`

```json
{
  "curve_id": "danio_rerio_control_smith2024_001",
  "species_latin": "Danio rerio",
  "species_common": "zebrafish",
  "treatment_category": "cryoprotectant",
  "treatment_name": "control",
  "motility_method": "CASA",
  "sperm_state": "fresh",
  "time_unit": "seconds",
  "time_points": [0, 15, 30, 45, 60, 90, 120],
  "motility_pct": [92.5, 78.3, 58.1, 41.2, 25.6, 10.8, 3.2],
  "motility_type": "total",
  "source_doi": "10.0000/example.2026.001",
  "source_figure": "Figure 2A",
  "extraction_method": "webplotdigitizer",
  "curator": "VA_Name",
  "quality_flag": "unverified"
}
```

## 5. Quality Assurance
* **Sanity check**: Motility can never be greater than 100 or less than 0. Time always goes up.
* **Accuracy**: Make sure you click exactly in the center of the data points on the graph.
* **Double Check**: Set `quality_flag` to `"unverified"`. The project lead will verify your extractions later.
