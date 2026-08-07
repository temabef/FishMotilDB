import streamlit as st
import pandas as pd
import json
import base64
from pydantic import BaseModel
import io

# Initialize Google GenAI SDK (only imported if available)
try:
    from google import genai
    from google.genai import types
except ImportError:
    st.error("google-genai package not found. Run pip install google-genai pydantic")
    st.stop()

# --- Pydantic Schema for Structured Output ---
class DataPoint(BaseModel):
    time_min: float
    motility_pct: float

class Curve(BaseModel):
    treatment_group: str
    marker_shape: str
    data_points: list[DataPoint]

class PlotData(BaseModel):
    curves: list[Curve]


# --- App Logic ---
st.set_page_config(page_title="FishMotilDB AI Digitizer", page_icon="🤖", layout="wide")
st.title("🤖 AI Batch Plot Digitizer")
st.markdown("Automate extraction of kinetic motility curves from multi-panel plots using Gemini 1.5 Pro.")

# Sidebar Configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("Gemini API Key", type="password", value="")
    
    st.markdown("---")
    st.subheader("Expected X-Axis Values")
    st.markdown("Define the exact experimental time points (comma-separated):")
    x_axis_input = st.text_input("Time Points (min)", value="5, 15, 30, 45, 60, 75, 90")

# Main Interface
uploaded_file = st.file_uploader("Upload Graph Image (PNG/JPG)", type=["png", "jpg", "jpeg"])

if uploaded_file and api_key:
    # Display the image
    st.image(uploaded_file, caption="Uploaded Plot", use_container_width=True)
    
    if st.button("🚀 Run AI Extraction", type="primary"):
        with st.spinner("Analyzing graph with Gemini 1.5 Pro... (This takes about 10-20 seconds)"):
            try:
                # Setup GenAI client
                client = genai.Client(api_key=api_key)
                
                # Convert uploaded image to bytes
                image_bytes = uploaded_file.getvalue()
                
                # The engineered prompt
                prompt = f"""
                You are an expert data analyst and cryobiologist. I am providing you with an image of a scientific plot (or multi-panel plot) showing fish sperm motility decline over time. 
                
                Your job is to act as a highly accurate batch plot digitizer and extract the data points (Time vs Motility %) for EVERY curve present in the image.
                
                CRITICAL INSTRUCTIONS:
                1. Identify the different treatment groups (usually labeled in sub-panels like 'Methanol', 'DMSO', 'DMA', 'Glycerol' or in a legend).
                2. Identify the marker shapes used for different concentrations (e.g., Diamond, Square, Triangle).
                3. Extract the X (time in minutes) and Y (motility %) coordinates for every point on every curve.
                4. **X-AXIS SNAPPING RULE:** You MUST snap your X-axis readings strictly to the following experimental timepoints: [{x_axis_input}]. Do not output messy decimal times. The researchers measured exactly at these timepoints.
                5. Output the structured JSON perfectly matching the requested schema. Do NOT miss any curves.
                """
                
                # Call Gemini API with Structured Outputs
                response = client.models.generate_content(
                    model='gemini-flash-latest',
                    contents=[
                        prompt,
                        types.Part.from_bytes(
                            data=image_bytes,
                            mime_type=uploaded_file.type
                        )
                    ],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=PlotData,
                        temperature=0.1
                    ),
                )
                
                # Parse the output
                parsed_data = response.parsed
                if not parsed_data or not parsed_data.curves:
                    st.error("Failed to parse curves from the image. Please try again.")
                    st.stop()
                
                st.success(f"Successfully extracted {len(parsed_data.curves)} curves!")
                
                # Convert to Pandas DataFrame
                # We want a format like: Incubation_time_min, Methanol_Diamond, etc.
                # First, collect all unique times
                all_times = sorted(list(set(pt.time_min for curve in parsed_data.curves for pt in curve.data_points)))
                
                df_dict = {"Incubation_time_min": all_times}
                for curve in parsed_data.curves:
                    col_name = f"{curve.treatment_group}_{curve.marker_shape}".replace(" ", "_")
                    # Create a dict mapping time to motility for this curve
                    pt_map = {pt.time_min: pt.motility_pct for pt in curve.data_points}
                    # Populate the column, inserting None if a timepoint is missing
                    df_dict[col_name] = [pt_map.get(t, None) for t in all_times]
                
                df = pd.DataFrame(df_dict)
                
                st.subheader("📊 Extracted Data")
                st.dataframe(df, use_container_width=True)
                
                # Provide CSV Download
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="⬇️ Download CSV",
                    data=csv,
                    file_name="ai_extracted_curves.csv",
                    mime="text/csv",
                )
                
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")

elif not api_key:
    st.info("👈 Please enter your Gemini API Key in the sidebar to begin.")
