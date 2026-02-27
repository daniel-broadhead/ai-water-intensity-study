# AI Infrastructure Water Footprint Analysis (2016–2024)

This project analyzes the water intensity of electricity infrastructure supporting AI data centers in the United States.

## Motivation
As AI adoption accelerates, attention has shifted toward its environmental footprint. While energy usage is widely studied, water consumption remains less understood. This project investigates how upstream electricity generation contributes to the water footprint of large-scale compute infrastructure.

## Key Questions
- Are power plants becoming more water efficient over time?
- How do cooling technologies affect water intensity?
- Which U.S. regions are more water-efficient for AI infrastructure?

## Data Sources
- U.S. Energy Information Administration (EIA Form 923)
- Plant-level electricity generation and cooling water data (2016–2024)

## Methods
- Built reproducible ETL pipeline in Python
- Merged generation and environmental datasets
- Computed water intensity metrics (m³ per MWh)
- Analyzed spatial and temporal trends

## Key Findings
- Cooling system design is the dominant driver of water intensity
- National efficiency improvements are gradual and uneven
- Strong geographic heterogeneity in water use

## Repository Structure
- `src/` – reusable data pipeline modules
- `notebooks/` – exploratory and modeling analysis
- `data/processed/` – final modeling dataset
- `report/` – full academic-style writeup

## Technologies Used
- Python (pandas, matplotlib, seaborn)
- Data engineering pipelines
- Public infrastructure datasets

## Example Findings
![Water Usage Trend](image.png)


## Author
Daniel Broadhead  
MS Computer Science – CU Boulder (in progress)