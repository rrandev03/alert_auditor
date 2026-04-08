# 🚨 Alert Auditing Agent
 
An AI-powered alert auditing system that preprocesses and evaluates applications alerts to provide alert hygiene recommendations.
 
---
 
## Project Structure
 
```
ALERT_AUDITOR/
├── tools/
│   ├── check_co_fire.py      # Tool to check application alerts that tend to co-fire
│   ├── check_fast_fire.py    # Tool to check application alerts that fire and resolve frequently (high flap rate)
│   └── preprocess.py         # Tool for generating summary statistics on alerting history
├── agent.py                  # Main AI agent orchestrating alert evaluation
├── app.py                    # Streamlit application 
├── data.py                   # Mock alert data generation 
├── evaluation.py             # Evaluation logic and metrics
├── evaluation.csv            # Evaluation dataset (mock dataset generated using data.py of 100 rows)
├── short.csv                 # Condensed dataset for quick testing
```
 
---
 
## Getting Started
 
### Prerequisites
 
- Python 3.9+
- pip
 
### Installation
 
```bash
git clone https://github.com/your-org/alert-auditor.git
cd alert-auditor
```
 
## Usage
 
### Run the Streamlit UI
 
```bash
streamlit run app.py
```

Then, upload your alerting history CSV, or click "Generate mock data" to generate fake alert data, which you can download and inspect. Click "Run Audit" to see the agent in action.
 
### Run the agent directly
 
```bash
python agent.py
```
 
### Run evaluation
 
```bash
python evaluation.py
```
 
---
 
## Evaluation
 
The project includes an evaluation framework to measure agent performance:
 
- **`evaluation.csv`** — Full evaluation dataset (100 mock alerts)
- **`evaluation.py`** — Runs the agent 10 times against the dataset and reports consistency metrics
 
---