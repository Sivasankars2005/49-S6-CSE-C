# PDF Management Tool (Flask)

A Python-based web application built with Flask that allows users to perform various operations on PDF files easily.

## 🚀 Features

- **Merge PDFs**: Combine multiple PDF files into a single document.
- **Split PDF**: Split a PDF into individual pages or extract a specific range.
- **Watermark PDF**: Add a custom text watermark to all pages of a PDF.
- **Extract Text**: Extract readable text from PDF documents.
- **Encrypt PDF**: Protect your PDFs with a password.
- **Clean UI**: User-friendly web interface.

## 📁 Project Structure

```text
ROLL_NO_49_BATCH_CSE_C/
├── Abstract/              # Project abstract and documentation
├── Report (PDF)/          # Final project report
├── Source Code/           # Main application code
│   ├── templates/         # HTML templates (index.html)
│   ├── uploads/           # Temporary uploaded files (auto-generated)
│   ├── outputs/           # Processed output files (auto-generated)
│   ├── app.py             # Flask server main logic
│   └── utils.py           # Helper functions for PDF validation
└── requirements.txt       # Project dependencies
```

## 🛠️ Installation

1. **Clone or Download** the project to your local machine.
2. **Open a Terminal** and navigate to the project root:
   ```powershell
   cd "ROLL_NO_49_BATCH_CSE_C"
   ```
3. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

## 🏃 How to Run

1. Navigate to the `Source Code` folder:
   ```powershell
   cd "Source Code"
   ```
2. Start the application:
   ```powershell
   python app.py
   ```
3. Open your browser and visit:  
   **[http://127.0.0.1:5000/](http://127.0.0.1:5000/)**

## 📦 Dependencies

- **Flask**: Web framework
- **Flask-CORS**: Handling Cross-Origin requests
- **pypdf**: PDF manipulation (merge, split, encrypt)
- **pdfplumber**: Advanced text extraction
- **reportlab**: Generating watermarks
- **werkzeug**: File handling and security
