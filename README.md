# PDF Text Extractor API

A REST API built with FastAPI to extract text and form fields from PDF files.

## Features

- ✅ Complete text extraction from PDF
- ✅ Detection and extraction of form fields
- ✅ Document metadata (title, author, creation date, etc.)
- ✅ PDF file validation
- ✅ Automatic documentation with Swagger UI
- ✅ Robust error handling
- ✅ Detailed logging
- ✅ Isolated virtual environment

## Installation

### Automatic installation (Recommended)

1. **Clone or download the project**
2. **Run the installation script:**
   ```bash
   chmod +x install.sh
   ./install.sh
   ```

   This script:
   - ✅ Automatically creates a virtual environment
   - ✅ Installs all dependencies
   - ✅ Creates convenience scripts
   - ✅ Configures the environment for development

### Manual installation

1. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install requests  # For the test client
   ```

3. **Install system dependencies (Ubuntu/Debian):**
   ```bash
   sudo apt-get install libmagic1
   ```

## Usage

### Convenience scripts (after automatic installation)

```bash
# Activate virtual environment
./activate_env.sh

# Run the API
./run_api.sh

# Test the API (in another terminal)
./test_api.sh
```

### Manual usage

1. **Activate virtual environment:**
   ```bash
   source venv/bin/activate
   ```

2. **Run the application:**
   ```bash
   python main.py
   ```

   Or alternatively:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

3. **Test the API:**
   ```bash
   python test_client.py
   ```

### Deactivate virtual environment

```bash
deactivate
```

## Available endpoints

- `GET /` - API information
- `GET /health` - Health check
- `POST /extract-pdf` - Extract text and form fields
- `GET /docs` - Interactive documentation (Swagger UI)
- `GET /redoc` - Alternative documentation (ReDoc)

### Usage example with curl

```bash
curl -X POST "http://localhost:8000/extract-pdf" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@your_file.pdf"
```

### Example with Python

```python
import requests

url = "http://localhost:8000/extract-pdf"
files = {"file": open("your_file.pdf", "rb")}

response = requests.post(url, files=files)
result = response.json()

print("Extracted text:", result["text_content"])
print("Form fields:", result["form_fields"])
print("Metadata:", result["metadata"])
```

## Response structure

```json
{
  "text_content": "Text extracted from PDF...",
  "form_fields": [
    {
      "field_name": "field_name",
      "field_type": "text",
      "field_value": "field_value",
      "page_number": 1,
      "coordinates": {
        "x1": 100.0,
        "y1": 200.0,
        "x2": 300.0,
        "y2": 220.0
      }
    }
  ],
  "metadata": {
    "title": "Document title",
    "author": "Author",
    "subject": "Subject",
    "creator": "Creator program",
    "producer": "Producer",
    "creation_date": "Creation date",
    "modification_date": "Modification date"
  },
  "total_pages": 5,
  "pdf_type": "text_based"
}
```

## PDF Type Detection

The API automatically analyzes PDFs to determine their type and provides appropriate feedback:

### PDF Types

- **`text_based`** - PDF contains extractable text (native PDF documents)
- **`image_based`** - PDF contains only scanned images (requires OCR for text extraction)
- **`mixed`** - PDF contains both text and images
- **`unknown`** - PDF type could not be determined

### Analysis Information

The `extraction_info.pdf_analysis` field contains detailed analysis:

```json
{
  "pdf_type": "image_based",
  "confidence": 0.95,
  "total_pages": 3,
  "pages_with_text": 0,
  "pages_with_images": 3,
  "total_text_length": 0,
  "text_pages_ratio": 0.0,
  "image_pages_ratio": 1.0
}
```

### Handling Image-based PDFs

When a PDF is detected as image-based, the API will:

1. Return `pdf_type: "image_based"`
2. Include a warning message in the text content
3. Provide analysis details to help understand why OCR is needed

Example response for image-based PDF:
```json
{
  "text_content": "[WARNING: This PDF appears to be image-based (scanned document). No text could be extracted. OCR would be required to extract text from images.]",
  "pdf_type": "image_based",
  "extraction_info": {
    "pdf_analysis": {
      "confidence": 0.95,
      "pages_with_text": 0,
      "pages_with_images": 3
    }
  }
}
```

## Supported form field types

- `text` - Text fields
- `button` - Buttons (checkboxes, radio buttons)
- `choice` - Dropdown lists
- `signature` - Signature fields
- `form_field` - Generic form fields
- `unknown` - Unidentified types

## Main dependencies

- **FastAPI**: Web framework for the API
- **PyPDF2**: Text and metadata extraction
- **pdfplumber**: Form field extraction
- **python-magic**: File type validation
- **uvicorn**: ASGI server

## Interactive documentation

Once the server is running, you can access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Project structure

```
text-extract/
├── venv/                    # Virtual environment (created automatically)
├── main.py                  # Main API
├── test_client.py           # Test client
├── requirements.txt         # Dependencies
├── install.sh              # Installation script
├── activate_env.sh         # Activation script (created automatically)
├── run_api.sh              # Run script (created automatically)
├── test_api.sh             # Test script (created automatically)
├── config.py               # Configuration
├── Dockerfile              # Containerization
├── docker-compose.yml      # Orchestration
├── README.md               # Documentation
├── examples.md             # Usage examples
└── .gitignore              # Files to ignore
```

## Important notes

- The API validates that the file is a valid PDF before processing it
- Extraction errors on individual pages do not stop the complete process
- Form fields are extracted with coordinate information when available
- Detailed logging helps diagnose problems
- **The virtual environment isolates dependencies from the system**
- **PDF type detection helps identify when OCR is needed for image-based PDFs**

## Troubleshooting

### python-magic installation error

On some Linux systems, you may need to install libmagic:

```bash
# Ubuntu/Debian
sudo apt-get install libmagic1

# CentOS/RHEL
sudo yum install file-devel
```

### venv module error

If the venv module is not available:

```bash
# Ubuntu/Debian
sudo apt-get install python3-venv

# CentOS/RHEL
sudo yum install python3-venv
```

### Corrupted or protected PDF files

The API handles corrupted PDF files gracefully, but password-protected PDFs may require additional handling.

### Image-based PDFs

If you receive `pdf_type: "image_based"`, the PDF contains only scanned images. To extract text, you'll need to:

1. Use an OCR service (like Tesseract, Google Vision API, or Azure Computer Vision)
2. Convert the PDF to images first
3. Process each image with OCR

### Virtual environment problems

If you have problems with the virtual environment:

```bash
# Remove and recreate
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Contributing

1. Fork the project
2. Create a branch for your feature
3. Commit your changes
4. Push to the branch
5. Open a Pull Request