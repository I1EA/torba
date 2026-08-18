# ADTC 2026 Submission Report: Torba - Pesticide Safety Assistant

## 1. Problem Definition

Farmers in Morocco and across Africa face significant challenges when using pesticides:

- Safety labels are often in technical French or English, which many farmers cannot understand well enough
- Information about pesticide risks, banned substances, and safe alternatives is scattered and inaccessible
- Banned pesticides remain in circulation because farmers lack awareness
- Most farmers do not have reliable internet access to look up safety information

Torba addresses these challenges by providing a lightweight, offline, multilingual tool that puts pesticide safety information directly in the hands of farmers.

## 2. Target Hardware

Torba is designed to run on the ADTC Standard Laptop, which represents the hardware most commonly available across Africa.

| Component | Specification |
|-----------|---------------|
| CPU | Intel Core i5-1135G7 @ 2.40GHz |
| RAM | 8 GB (7.8 GB usable) |
| Storage | 256 GB SSD |
| OS | Ubuntu 22.04 LTS (tested in WSL) |

The application uses approximately 155 MB of RAM during operation, well within the 7 GB limit.

## 3. Technical Approach

### Architecture

Torba uses a simple, reliable architecture with no external dependencies:

- **Database**: SQLite stores pesticide information including risk levels, health effects, safety tips, alternatives, and translations
- **Interface**: Streamlit provides a clean, accessible user interface
- **Language Support**: English, Arabic, and French with dynamic content switching
- **Search**: Fuzzy search using Python's difflib for typo-tolerant queries

### Key Design Decisions

- **Offline First**: All data is stored locally. No internet connection is required.
- **No AI Dependency**: Unlike other submissions, Torba does not rely on large language models that require significant RAM or CPU. This ensures reliable performance on low-end hardware and avoids hallucination risks.
- **Multilingual**: Arabic and French support is built in, with translations stored directly in the database.
- **Simple and Fast**: The entire application loads in under 2 seconds and responds instantly to queries.

## 4. Data Sources

All pesticide data is sourced from authoritative organizations:

- **ONSSA** (Office National de Sécurité Sanitaire des Produits Alimentaires - Morocco)
- **EU Pesticides Database**
- **World Health Organization (WHO)**
- **INRA** (Institut National de la Recherche Agronomique - Morocco)

Soil color analysis is based on INRA research: "Digital color analysis for soil organic matter prediction".

## 5. African Language Bonus

Torba provides meaningful functionality in Arabic, an African language spoken by millions across North Africa:

- Full interface translation: all labels, buttons, and messages appear in Arabic
- Pesticide information is displayed in Arabic where available
- Right-to-left (RTL) text support is built into the interface

Farmers can switch between English, Arabic, and French at any time using the sidebar selector.

## 6. Memory Usage

| Metric | Value |
|--------|-------|
| Peak RAM Usage | ~155 MB |
| Database Size | ~20 KB |
| Storage Required | < 50 MB |
| CPU Usage | Minimal |

The application runs comfortably within the 7 GB memory ceiling.

## 7. How to Run

### Prerequisites

- Python 3.8 or higher
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/I1EA/torba.git
cd torba

# Create and activate a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
