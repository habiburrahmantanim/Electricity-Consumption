# Electricity Consumption Dashboard

An interactive dashboard for exploring electricity consumption across three power zones. The project includes a Streamlit web application, a Power BI report, and a ten-minute electricity consumption dataset from January to December 2017.

## Features

- Filter consumption data by date range and power zone
- View key metrics for total consumption, temperature, humidity, and peak hour
- Explore monthly consumption trends and zone-level shares
- Compare average hourly and weekday consumption
- Analyze the relationship between humidity and electricity consumption
- Review monthly totals in a searchable data table

## Dataset

`powerconsumption.csv` contains 52,416 rows of ten-minute readings with no missing values. The data covers January 1 through December 30, 2017.

| Field | Description |
|---|---|
| `Datetime` | Date and time of the recording |
| `Temperature` | Temperature in Celsius |
| `Humidity` | Concentration of water vapor in the air |
| `WindSpeed` | Wind speed in kilometers per hour |
| `GeneralDiffuseFlows` | Diffuse emission-gas flow into the broader atmosphere |
| `DiffuseFlows` | Diffuse emission-gas flow into the local atmosphere |
| `PowerConsumption_Zone1` | Consumption in kWh for Power Zone 1 |
| `PowerConsumption_Zone2` | Consumption in kWh for Power Zone 2 |
| `PowerConsumption_Zone3` | Consumption in kWh for Power Zone 3 |

Detailed field descriptions are also available in `powerconsumption_datadictionary.csv`.

## Technologies

- Python
- Streamlit
- Pandas
- Altair
- Pytest
- Power BI

## Getting Started

### Prerequisites

- Python 3.10 or later
- pip

### Installation

Clone the repository and enter the project directory:

```bash
git clone <your-repository-url>
cd <repository-directory>
```

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### Run the Dashboard

```bash
streamlit run app.py
```

Then open the local URL shown in the terminal, typically `http://localhost:8501`.

### Run Tests

```bash
pytest
```

The test verifies that the dashboard launches successfully and renders its metric cards and summary table.

## Project Files

- `app.py` - Streamlit dashboard application
- `test_app.py` - Streamlit application test
- `powerconsumption.csv` - Electricity consumption dataset
- `powerconsumption_datadictionary.csv` - Field descriptions
- `Electricity Consumption.pbix` - Power BI report
- `main.ipynb` - Reserved notebook file
- `requirements.txt` - Python dependencies
- `.streamlit/config.toml` - Streamlit theme and server configuration

## Deployment

The dashboard can be deployed to Streamlit Community Cloud or another Python hosting service. Ensure the repository includes `app.py`, `requirements.txt`, and `powerconsumption.csv`.
