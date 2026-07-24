"""
FishMotilDB Dashboard — Interactive web app for exploring fish sperm motility data.

Run locally:
    streamlit run dashboard/app.py

Features:
    1. Curve Explorer — filter by species, treatment, sperm state
    2. Model Fitter — fit exponential/Weibull/segmented to any curve
    3. Database Overview — summary statistics and metadata table
    4. Raw Data Download — export filtered data as CSV
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from fishmotildb.io import load_database
from fishmotildb.models import (
    compare_models,
    fit_exponential_decay,
    fit_weibull,
    fit_segmented_linear,
)

# ── Page Config ──────────────────────────────────────────────────────

st.set_page_config(
    page_title="FishMotilDB",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ───────────────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global font */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Hero header */
    .hero-header {
        background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        color: white;
    }
    .hero-header h1 {
        font-size: 2.2rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-header p {
        font-size: 1.05rem;
        opacity: 0.85;
        margin: 0.3rem 0 0 0;
        font-weight: 300;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        text-align: center;
        color: white;
    }
    .metric-card .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #41b6c4, #2bd2c4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-card .metric-label {
        font-size: 0.85rem;
        opacity: 0.7;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 0.3rem;
    }

    /* Section headers */
    .section-header {
        font-size: 1.3rem;
        font-weight: 600;
        color: #e0e0e0;
        border-bottom: 2px solid #2bd2c4;
        padding-bottom: 0.5rem;
        margin: 1.5rem 0 1rem 0;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f2027 0%, #203a43 100%);
    }
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {
        color: #41b6c4;
    }

    /* Info box */
    .info-box {
        background: rgba(43, 210, 196, 0.08);
        border: 1px solid rgba(43, 210, 196, 0.25);
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin: 1rem 0;
        font-size: 0.9rem;
    }

    /* Hide default streamlit styling */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ── Data Loading ─────────────────────────────────────────────────────

def get_database():
    """Load the full database (uncached for live updates)."""
    df = load_database()
    return df


def parse_list_col(val):
    """Parse a list column that might be a JSON string."""
    if isinstance(val, str):
        return json.loads(val)
    return val


# ── Color Palette ────────────────────────────────────────────────────

COLORS = [
    "#41b6c4", "#e6550d", "#756bb1", "#31a354",
    "#d62728", "#ff7f0e", "#9467bd", "#8c564b",
    "#e377c2", "#2b5c8f", "#bcbd22", "#17becf",
]


# ── Main App ─────────────────────────────────────────────────────────

def main():
    # Load data
    df = get_database()

    if df.empty:
        st.error("No data found! Add JSON curve files to `data/raw/` and reload.")
        return

    # ── Hero Header ──────────────────────────────────────────────────
    st.markdown("""
    <div class="hero-header">
        <h1>🐟 FishMotilDB</h1>
        <p>Interactive database of fish sperm motility decline curves from cryopreservation studies</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Sidebar Filters ──────────────────────────────────────────────
    with st.sidebar:
        st.markdown("## 🔬 Filters")

        # Species filter
        species_options = sorted(df["species_common"].unique())
        selected_species = st.multiselect(
            "Species",
            species_options,
            default=species_options,
            help="Filter by species"
        )

        # Treatment Category filter
        category_options = sorted(df["treatment_category"].unique())
        selected_categories = st.multiselect(
            "Treatment Category",
            category_options,
            default=category_options,
            help="Filter by broad treatment category (e.g., cryoprotectant)"
        )

        # Treatment filter
        treatment_options = sorted(df["treatment_name"].unique())
        selected_treatments = st.multiselect(
            "Treatment Name",
            treatment_options,
            default=treatment_options,
            help="Filter by specific treatment"
        )

        # Sperm state filter
        state_options = sorted(df["sperm_state"].unique())
        selected_states = st.multiselect(
            "Sperm State",
            state_options,
            default=state_options,
            help="Fresh, cryopreserved, or post-thaw"
        )

        # Motility type filter
        motility_options = sorted(df["motility_type"].unique())
        selected_motility = st.multiselect(
            "Motility Type",
            motility_options,
            default=motility_options,
        )

        st.markdown("---")
        st.markdown("## 📐 Model Fitting")
        fit_model = st.selectbox(
            "Fit Model",
            ["None", "Exponential Decay", "Weibull Decay", "Segmented Linear", "Compare All"],
            help="Overlay a fitted model on each curve"
        )

        st.markdown("---")
        st.markdown("""
        <div class="info-box">
            <strong>FishMotilDB v0.1</strong><br>
            Curated database of fish sperm motility time-course curves
            extracted from published cryopreservation studies.
        </div>
        """, unsafe_allow_html=True)

    # ── Apply Filters ────────────────────────────────────────────────
    mask = (
        df["species_common"].isin(selected_species) &
        df["treatment_category"].isin(selected_categories) &
        df["treatment_name"].isin(selected_treatments) &
        df["sperm_state"].isin(selected_states) &
        df["motility_type"].isin(selected_motility)
    )
    filtered = df[mask].copy()

    # ── Metric Cards ─────────────────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(filtered)}</div>
            <div class="metric-label">Curves</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        n_species = filtered["species_common"].nunique() if not filtered.empty else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{n_species}</div>
            <div class="metric-label">Species</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        n_treatments = filtered["treatment_name"].nunique() if not filtered.empty else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{n_treatments}</div>
            <div class="metric-label">Treatments</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        n_dois = filtered["source_doi"].nunique() if not filtered.empty else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{n_dois}</div>
            <div class="metric-label">Papers</div>
        </div>
        """, unsafe_allow_html=True)

    if filtered.empty:
        st.warning("No curves match the selected filters. Adjust your filters in the sidebar.")
        return

    # ── Tab Layout ───────────────────────────────────────────────────
    tab1, tab2, tab3 = st.tabs(["📈 Curve Explorer", "🧮 Model Analysis", "📋 Data Table"])

    # ── TAB 1: Curve Explorer ────────────────────────────────────────
    with tab1:
        st.markdown('<div class="section-header">Motility Decline Curves</div>', unsafe_allow_html=True)

        fig = go.Figure()

        for i, (_, row) in enumerate(filtered.iterrows()):
            tp = parse_list_col(row["time_points"])
            mp = parse_list_col(row["motility_pct"])
            color = COLORS[i % len(COLORS)]
            # Build a nice academic label: "Scherr et al. 2015 - Manual Activation"
            authors = row.get("source_authors")
            if pd.isna(authors) or not authors:
                first_author = "Unknown"
            else:
                first_author = str(authors).split(',')[0].strip().title() + " et al."
            
            year = row.get("source_year")
            year_str = f"({int(year)})" if not pd.isna(year) and year else ""
            
            label = f"{first_author} {year_str} — {row['treatment_name']}".replace("  ", " ")

            # Main data line
            fig.add_trace(go.Scatter(
                x=tp, y=mp,
                mode="lines+markers",
                name=label,
                line=dict(color=color, width=2.5),
                marker=dict(size=8, color=color, line=dict(width=1, color="white")),
                hovertemplate=(
                    f"<b>{label}</b><br>"
                    "Time: %{x}s<br>"
                    "Motility: %{y:.1f}%<br>"
                    "<extra></extra>"
                ),
            ))

            # Add fitted model if selected
            if fit_model != "None":
                t_arr = np.array(tp, dtype=float)
                m_arr = np.array(mp, dtype=float)

                try:
                    if fit_model == "Exponential Decay":
                        result = fit_exponential_decay(t_arr, m_arr)
                    elif fit_model == "Weibull Decay":
                        result = fit_weibull(t_arr, m_arr)
                    elif fit_model == "Segmented Linear":
                        result = fit_segmented_linear(t_arr, m_arr)
                    elif fit_model == "Compare All":
                        comp = compare_models(t_arr, m_arr)
                        result = comp.results[0]  # Best model

                    # Fine-grained fit line
                    t_fine = np.linspace(t_arr.min(), t_arr.max(), 100)
                    if result.model_name == "Exponential Decay":
                        from fishmotildb.models import _exp_decay
                        y_fine = _exp_decay(t_fine, *[result.parameters[k] for k in ["M0", "k"]])
                    elif result.model_name == "Weibull Decay":
                        from fishmotildb.models import _weibull_decay
                        y_fine = _weibull_decay(t_fine, *[result.parameters[k] for k in ["M0", "lambda", "kappa"]])
                    elif result.model_name == "Segmented Linear":
                        from fishmotildb.models import _segmented_linear
                        y_fine = _segmented_linear(t_fine, *[result.parameters[k] for k in ["M0", "slope1", "breakpoint", "slope2"]])
                    else:
                        y_fine = np.interp(t_fine, t_arr, result.fitted_values)

                    fig.add_trace(go.Scatter(
                        x=t_fine.tolist(), y=y_fine.tolist(),
                        mode="lines",
                        name=f"Fit: {result.model_name} (R²={result.r_squared:.3f})",
                        line=dict(color=color, width=1.5, dash="dash"),
                        showlegend=True,
                        hovertemplate=(
                            f"<b>{result.model_name}</b><br>"
                            f"R² = {result.r_squared:.4f}<br>"
                            "Time: %{x:.1f}s<br>"
                            "Fitted: %{y:.1f}%<br>"
                            "<extra></extra>"
                        ),
                    ))
                except Exception as e:
                    st.caption(f"⚠️ Fitting failed for {row['curve_id']}: {e}")

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(15,32,39,0.6)",
            font=dict(family="Inter", size=13),
            title=dict(
                text="Sperm Motility Decline Over Time",
                font=dict(size=18, color="#e0e0e0"),
            ),
            xaxis=dict(
                title="Time Post-Activation",
                gridcolor="rgba(255,255,255,0.08)",
                zeroline=False,
            ),
            yaxis=dict(
                title="Motility (%)",
                range=[-5, 105],
                gridcolor="rgba(255,255,255,0.08)",
                zeroline=False,
            ),
            legend=dict(
                bgcolor="rgba(15,32,39,0.8)",
                bordercolor="rgba(255,255,255,0.1)",
                borderwidth=1,
                font=dict(size=11),
            ),
            height=550,
            margin=dict(l=60, r=30, t=60, b=50),
            hovermode="x unified",
        )

        st.plotly_chart(fig, use_container_width=True)

    # ── TAB 2: Model Analysis ────────────────────────────────────────
    with tab2:
        st.markdown('<div class="section-header">Curve Fitting & Model Comparison</div>', unsafe_allow_html=True)

        # Let user select a specific curve
        curve_ids = filtered["curve_id"].tolist()
        selected_curve = st.selectbox("Select curve to analyze", curve_ids)

        if selected_curve:
            row = filtered[filtered["curve_id"] == selected_curve].iloc[0]
            tp = np.array(parse_list_col(row["time_points"]), dtype=float)
            mp = np.array(parse_list_col(row["motility_pct"]), dtype=float)

            authors = row.get("source_authors", "Unknown Authors")
            if pd.isna(authors): authors = "Unknown Authors"
            
            year = row.get("source_year", "")
            year_str = f" ({int(year)})" if not pd.isna(year) and year else ""
            
            doi_link = f"https://doi.org/{row['source_doi']}"
            
            st.markdown(f"""
            <div class="info-box">
                <strong>{row['treatment_name']}</strong> — {row['species_latin']}<br>
                <small style="color: #41b6c4;">{authors}{year_str}</small><br>
                <a href="{doi_link}" target="_blank" style="color: #2bd2c4;">Read Paper ↗</a>
                | Figure: {row['source_figure']} | Method: {row['motility_method']}
            </div>
            """, unsafe_allow_html=True)

            # Run all models
            try:
                comparison = compare_models(tp, mp)

                # Display ranking
                ranking_df = pd.DataFrame(comparison.ranking)
                ranking_df.columns = ["Model", "AIC", "BIC", "R²"]
                ranking_df["AIC"] = ranking_df["AIC"].round(2)
                ranking_df["BIC"] = ranking_df["BIC"].round(2)
                ranking_df["R²"] = ranking_df["R²"].round(4)

                col_a, col_b = st.columns([1, 2])

                with col_a:
                    st.markdown("#### 🏆 Model Ranking (by AIC)")
                    st.dataframe(ranking_df, use_container_width=True, hide_index=True)

                    best = comparison.results[0]
                    st.markdown(f"**Best model:** {best.model_name}")
                    st.markdown("**Parameters:**")
                    for name, val in best.parameters.items():
                        lo, hi = best.parameter_ci[name]
                        st.markdown(f"- `{name}` = {val:.4f} (95% CI: {lo:.4f} – {hi:.4f})")

                with col_b:
                    # Plot all fits
                    fit_fig = go.Figure()

                    # Raw data
                    fit_fig.add_trace(go.Scatter(
                        x=tp.tolist(), y=mp.tolist(),
                        mode="markers",
                        name="Observed",
                        marker=dict(size=10, color="#41b6c4", line=dict(width=1.5, color="white")),
                    ))

                    t_fine = np.linspace(tp.min(), tp.max(), 200)
                    fit_colors = ["#e6550d", "#756bb1", "#31a354"]

                    for j, result in enumerate(comparison.results):
                        try:
                            if result.model_name == "Exponential Decay":
                                from fishmotildb.models import _exp_decay
                                y_fine = _exp_decay(t_fine, *[result.parameters[k] for k in ["M0", "k"]])
                            elif result.model_name == "Weibull Decay":
                                from fishmotildb.models import _weibull_decay
                                y_fine = _weibull_decay(t_fine, *[result.parameters[k] for k in ["M0", "lambda", "kappa"]])
                            elif result.model_name == "Segmented Linear":
                                from fishmotildb.models import _segmented_linear
                                y_fine = _segmented_linear(t_fine, *[result.parameters[k] for k in ["M0", "slope1", "breakpoint", "slope2"]])
                            else:
                                y_fine = np.interp(t_fine, tp, result.fitted_values)

                            fit_fig.add_trace(go.Scatter(
                                x=t_fine.tolist(), y=y_fine.tolist(),
                                mode="lines",
                                name=f"{result.model_name} (R²={result.r_squared:.3f})",
                                line=dict(color=fit_colors[j % len(fit_colors)], width=2.5),
                            ))
                        except Exception:
                            pass

                    fit_fig.update_layout(
                        template="plotly_dark",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(15,32,39,0.6)",
                        font=dict(family="Inter"),
                        title=f"Model Comparison: {selected_curve}",
                        xaxis=dict(title="Time (s)", gridcolor="rgba(255,255,255,0.08)"),
                        yaxis=dict(title="Motility (%)", range=[-5, 105], gridcolor="rgba(255,255,255,0.08)"),
                        height=450,
                        legend=dict(bgcolor="rgba(15,32,39,0.8)"),
                    )

                    st.plotly_chart(fit_fig, use_container_width=True)

            except Exception as e:
                st.error(f"Model fitting failed: {e}")

    # ── TAB 3: Data Table ────────────────────────────────────────────
    with tab3:
        st.markdown('<div class="section-header">Raw Database Records</div>', unsafe_allow_html=True)

        # Show metadata columns only (not the arrays)
        display_cols = [c for c in filtered.columns if c not in ("time_points", "motility_pct")]
        st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

        # Download button
        csv_data = filtered.to_csv(index=False)
        st.download_button(
            label="📥 Download Filtered Data as CSV",
            data=csv_data,
            file_name="fishmotildb_export.csv",
            mime="text/csv",
        )

        # Show individual curve data
        st.markdown("#### Curve Data Points")
        for _, row in filtered.iterrows():
            with st.expander(f"📊 {row['curve_id']} — {row['treatment_name']}"):
                tp = parse_list_col(row["time_points"])
                mp = parse_list_col(row["motility_pct"])
                curve_df = pd.DataFrame({"Time (s)": tp, "Motility (%)": mp})
                st.dataframe(curve_df, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
