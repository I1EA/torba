# Torba: Pesticide Safety Checker

A tool for farmers to check pesticide safety, find safer alternatives, and understand health risks.

[![CI](https://github.com/I1EA/torba/actions/workflows/ci.yml/badge.svg)](https://github.com/I1EA/torba/actions/workflows/ci.yml)

Hackathon page: [Torba on Devpost](https://devpost.com/software/torba)

![Torba search result for chlorpyrifos, with risk level, ban status, and hazard symbols](docs/torba-demo.png)

## Why This Exists
Many farmers don't have access to information about the pesticides they frequently use, their risks, whether they are banned, and the safety measures they must follow to use them.

## Features
- Multilingual support: English, Arabic, French
- Offline (no internet required)
- 23+ pesticides with safety data
- Fuzzy search for pesticide names
- Risk levels (HIGH, MEDIUM, LOW)
- Safety tips and alternatives
- Soil color analysis
- Sample searches so the app is easy to try
- Colour-coded risk and hazard symbols, with H and P phrases in the selected language
- Optional offline check of Moroccan homologation (crop, dose, and pre-harvest interval) from the official ONSSA index

## Tech Stack
- Python
- Streamlit
- Pandas
- SQLite

## How to Run
Clone the repository
```bash
git clone https://github.com/I1EA/torba.git
cd torba
```

## Quick start

Python 3.10 or newer. From the project folder:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL Streamlit prints. Choose a language in the sidebar, then pick an example such as `chlorpyrifos` or `Roundup`. A misspelling such as `glyfosate` suggests the closest name.

There is also a small command-line lookup:

```bash
python torba_simple.py
```

## Tests

```bash
pip install -r requirements-dev.txt
ruff check .
pytest
```

GitHub Actions runs the same ruff and pytest checks on every push and pull request.

## Updating the ONSSA data

Torba can read an offline copy of the official Moroccan phytosanitary index:

https://eservice.onssa.gov.ma/IndPesticide.aspx

The public site often refuses connections from outside Morocco (the TLS handshake is closed, or the page comes back empty). This repository does not ship product rows from that index. `data/onssa_index.csv` has the column headers only until the script below is run from a Moroccan connection. Do not fill it from third-party catalogues.

From the project folder, on a network that can open the ONSSA site:

```bash
python scripts/update_onssa.py
```

The script sends a named user agent, waits between requests, and walks the ASP.NET form with `__VIEWSTATE` paging. It writes `data/onssa_index.csv` with a fetched-at date and the source URL. If the download fails or no usage table is found, it leaves any previous file unchanged.

An optional GitHub Actions workflow (`.github/workflows/update-onssa.yml`) runs that script on the first day of each month and opens a pull request when the CSV changes. The job fails when the runner cannot reach ONSSA, which is expected outside Morocco.

In the app, a search then shows whether that product or active substance appears in the local index, and for which crop, with the dose and the DAR (délai avant récolte). The screen repeats ONSSA's rule: if in doubt, only the official homologation or sale-authorisation certificate counts.

## Deploy on Streamlit Community Cloud

The app can be hosted for free on [Streamlit Community Cloud](https://share.streamlit.io). Nothing in this repository has been deployed.

1. Push the repository to GitHub.
2. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub.
3. Choose **Create app**, then **Yup, I have an app**.
4. Select this repository, the branch you want to publish, and `app.py` as the main file.
5. Under **Advanced settings**, leave the Python version at 3.12 (the Community Cloud default). Dependencies come from `requirements.txt`.

Community Cloud runs `streamlit run` with the repository root as the working directory, which is where `data/pesticides.db` and `data/onssa_index.csv` live. The safety notes work offline. The homologation table stays empty until `data/onssa_index.csv` contains rows from the official index.