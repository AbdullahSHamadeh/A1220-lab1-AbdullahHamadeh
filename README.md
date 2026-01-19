# Receipt Reader

A command-line tool that extracts structured information from receipt images using a large language model.

## Features
- Reads receipt images from a folder
- Extracts:
  - Date
  - Vendor
  - Total amount
  - Category
- Outputs a JSON object mapping filenames to extracted data

## Setup

### 1. Create virtual environment
```bash
python -m venv .venv
source .venv/bin/activate
