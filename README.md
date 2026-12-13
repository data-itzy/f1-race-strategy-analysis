# F1 Race Strategy & Performance Analytics

An interactive motorsport data-analysis dashboard built with Python, Streamlit, FastF1, Pandas and Plotly. It explores publicly accessible Formula 1 timing data through four analysis areas: session overview, driver pace, tire stints and pit-stop patterns.

## Project objectives
- Compare driver lap-time performance within a selected session.
- Explore lap-time changes against tire age and compound.
- Summarize recorded pit entries.
- Present session data through an interactive dashboard.

## Technology
- **Python** — application and data processing
- **FastF1** — access to publicly available F1 timing/session data
- **Pandas** — data preparation and aggregation
- **Plotly** — interactive visualizations
- **Streamlit** — dashboard interface

## Run locally
1. Install Python 3.10 or newer.
2. Clone this repository:
   ```bash
   git clone https://github.com/YOUR-USERNAME/f1-race-strategy-analytics.git
   cd f1-race-strategy-analytics
   ```
3. Create and activate a virtual environment (recommended).
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Start the dashboard:
   ```bash
   streamlit run app.py
   ```

The first data request may take several minutes. FastF1 caches downloaded data locally in `fastf1_cache/`.

## How to use
Choose a season, Grand Prix and session from the sidebar, then click **Load session data**. Explore the tabs:
- **Race overview:** driver classification by best and median valid lap time.
- **Driver pace:** lap-by-lap comparison for selected drivers.
- **Tire strategy:** lap time plotted against tire age, with stint summaries.
- **Pit-stop analysis:** recorded pit entries by driver and lap.

## Methodology and limitations
- Data is requested from FastF1 at runtime; the dashboard does not ship with fabricated race results.
- Data availability depends on the selected event/session and the upstream source.
- Valid-lap filtering uses the available accuracy flag and excludes pit-in and pit-out laps where those fields exist. This is a practical comparison filter, not a complete race-control adjustment.
- Lap time is affected by traffic, track evolution, weather, safety cars, fuel load and other factors. These charts are descriptive and do not establish causation.
- A pit entry count is not the same as stationary pit-stop service duration.
- This project uses public timing data and is not affiliated with Formula 1, the FIA or any team. It does not use proprietary team data.

## Future improvements
- Normalize pace for safety-car and virtual-safety-car periods.
- Add weather and track-condition context.
- Estimate stint-level degradation using regression with documented assumptions.
- Add race-to-race comparisons and a dedicated strategy simulation.
- Add automated tests and continuous integration.

## Author
Independent motorsport data analytics portfolio project.
