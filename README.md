# Billing Software (Tkinter + SQLite)

A simple offline desktop billing software for Windows, built with Python, Tkinter, and SQLite.

## Features
- Product & Customer management
- Invoice creation with tax/discount
- PDF export of invoices
- Sales reports with filters
- User-friendly GUI

## Installation
1. Install Python 3.8+
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the app:
   ```
   python main.py
   ```

## Build Windows EXE
1. Install PyInstaller:
   ```
   pip install pyinstaller
   ```
2. Build executable:
   ```
   pyinstaller --onefile --windowed main.py
   ```
   The `.exe` will be in the `dist/` folder.

## Project Structure
- `main.py` — Launch file
- `ui/` — GUI logic
- `db/` — SQLite logic
- `utils/` — helper functions
- `invoices/` — PDF templates
- `assets/` — logos/images

## Notes
- Fully offline, works on any Windows PC
- No Django/Flask, pure Tkinter
- Future ready for barcode/inventory features 