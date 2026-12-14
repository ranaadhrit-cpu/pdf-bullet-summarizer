# PaperBrief — PDF Bullet Summarizer

A small Flask web application that accepts a PDF, extracts selectable text, sends it to an AI model, and displays a bullet-point summary.

## Requirements
- Python 3.10 or newer
- An OpenAI API key with API access

## Run on Windows

1. Extract this ZIP file.
2. Open the extracted `pdf_bullet_summarizer` folder in VS Code.
3. Open the VS Code terminal: **Terminal → New Terminal**.
4. Create a virtual environment:

   ```powershell
   py -m venv venv
   ```

5. Activate it:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt in VS Code and run:

   ```cmd
   venv\Scripts\activate.bat
   ```

6. Install the packages:

   ```powershell
   pip install -r requirements.txt
   ```

7. Set your API key in the terminal (replace the example with your own key):

   ```powershell
   $env:OPENAI_API_KEY="YOUR_API_KEY"
   ```

   Do not paste your API key into frontend JavaScript or commit it to GitHub.

8. Start the app:

   ```powershell
   python app.py
   ```

9. Open the local address printed in the terminal, usually `http://127.0.0.1:5000`.

## How it works
1. The browser uploads the selected PDF to the Flask backend.
2. `pypdf` extracts text from the PDF.
3. The backend sends the extracted text to the OpenAI API.
4. The app displays the returned summary as bullet points.

## Current limitations
- Scanned/image-only PDFs need OCR; this starter version reports when it cannot find selectable text.
- Very long documents are shortened to the first 90,000 characters before summarization.
- The upload limit is 20 MB.
- The API key is read from the server environment. API usage may incur charges.

## Suggested next improvements
- OCR for scanned PDFs.
- Page-range selection.
- Summary length options (short, medium, detailed).
- Download summary as TXT or PDF.
- Chunking and combining summaries for very large documents.
