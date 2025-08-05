#!/bin/bash

# Installation script for PDF Text Extractor API

echo "🚀 Installing PDF Text Extractor API..."
echo "======================================"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install it first."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install it first."
    exit 1
fi

echo "✅ pip3 found"

# Check if venv is available
if ! python3 -c "import venv" 2>/dev/null; then
    echo "❌ The venv module is not available. Installing..."
    if command -v apt-get &> /dev/null; then
        sudo apt-get update
        sudo apt-get install -y python3-venv
    elif command -v yum &> /dev/null; then
        sudo yum install -y python3-venv
    elif command -v dnf &> /dev/null; then
        sudo dnf install -y python3-venv
    else
        echo "❌ Could not install python3-venv automatically. Please install it manually."
        exit 1
    fi
fi

# Install system dependencies (for python-magic)
if command -v apt-get &> /dev/null; then
    echo "📦 Installing libmagic (Ubuntu/Debian)..."
    sudo apt-get update
    sudo apt-get install -y libmagic1
elif command -v yum &> /dev/null; then
    echo "📦 Installing file-devel (CentOS/RHEL)..."
    sudo yum install -y file-devel
elif command -v dnf &> /dev/null; then
    echo "📦 Installing file-devel (Fedora)..."
    sudo dnf install -y file-devel
else
    echo "⚠️  Could not detect package manager. You may need to install libmagic manually."
fi

# Create virtual environment automatically
echo "🔧 Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  The venv directory already exists. Do you want to delete it and create a new one? (y/n): "
    read -r recreate_venv
    if [[ $recreate_venv =~ ^[Yy]$ ]]; then
        echo "🗑️  Deleting existing virtual environment..."
        rm -rf venv
    else
        echo "✅ Using existing virtual environment"
    fi
fi

if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created successfully"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Verify that the virtual environment is activated
if [[ "$VIRTUAL_ENV" != "" ]]; then
    echo "✅ Virtual environment activated: $VIRTUAL_ENV"
    echo "🐍 Python in use: $(which python)"
    echo "📦 pip in use: $(which pip)"
else
    echo "❌ Error: Could not activate virtual environment"
    exit 1
fi

# Update pip in the virtual environment
echo "📦 Updating pip..."
pip install --upgrade pip

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Error installing dependencies"
    exit 1
fi

# Install requests for the test client
echo "📦 Installing requests for the test client..."
pip install requests

# Create activation script
echo "📝 Creating activation script..."
cat > activate_env.sh << 'EOF'
#!/bin/bash
# Script to activate the PDF Text Extractor virtual environment

if [ -d "venv" ]; then
    echo "🔧 Activating virtual environment..."
    source venv/bin/activate
    echo "✅ Virtual environment activated"
    echo "🐍 Python: $(which python)"
    echo "�� pip: $(which pip)"
    echo ""
    echo "To run the API:"
    echo "  python main.py"
    echo ""
    echo "To test the API:"
    echo "  python test_client.py"
    echo ""
    echo "To deactivate the virtual environment:"
    echo "  deactivate"
else
    echo "❌ Virtual environment not found. Run ./install.sh first."
fi
EOF

chmod +x activate_env.sh

# Create run script
echo "📝 Creating run script..."
cat > run_api.sh << 'EOF'
#!/bin/bash
# Script to run the API with the virtual environment activated

if [ -d "venv" ]; then
    source venv/bin/activate
    echo "🚀 Starting PDF Text Extractor API..."
    python main.py
else
    echo "❌ Virtual environment not found. Run ./install.sh first."
fi
EOF

chmod +x run_api.sh

# Create test script
echo "📝 Creating test script..."
cat > test_api.sh << 'EOF'
#!/bin/bash
# Script to test the API with the virtual environment activated

if [ -d "venv" ]; then
    source venv/bin/activate
    echo "🧪 Running test client..."
    python test_client.py
else
    echo "❌ Virtual environment not found. Run ./install.sh first."
fi
EOF

chmod +x test_api.sh

# Create analysis script
echo "📝 Creating analysis script..."
cat > analyze_pdf.sh << 'EOF'
#!/bin/bash
# Script to analyze PDFs with the virtual environment activated

if [ -d "venv" ]; then
    source venv/bin/activate
    
    if [ $# -eq 0 ]; then
        echo "🧪 PDF Analyzer to diagnose form fields"
        echo "Usage: ./analyze_pdf.sh <file.pdf>"
        echo ""
        echo "Example:"
        echo "  ./analyze_pdf.sh document.pdf"
        exit 1
    fi
    
    pdf_file="$1"
    
    if [ ! -f "$pdf_file" ]; then
        echo "❌ File $pdf_file does not exist"
        exit 1
    fi
    
    if [[ ! "$pdf_file" =~ \.pdf$ ]]; then
        echo "❌ File $pdf_file is not a PDF"
        exit 1
    fi
    
    echo "🔍 Analyzing PDF: $pdf_file"
    python pdf_analyzer.py "$pdf_file"
else
    echo "❌ Virtual environment not found. Run ./install.sh first."
fi
EOF

chmod +x analyze_pdf.sh

echo ""
echo "🎉 Installation completed!"
echo ""
echo "📋 Scripts created:"
echo "  ./activate_env.sh  - Activate virtual environment"
echo "  ./run_api.sh       - Run the API"
echo "  ./test_api.sh      - Test the API"
echo "  ./analyze_pdf.sh   - Analyze PDF structure"
echo ""
echo "🚀 To start using the API:"
echo "  1. Activate virtual environment: ./activate_env.sh"
echo "  2. Run API: ./run_api.sh"
echo "  3. In another terminal: ./test_api.sh"
echo ""
echo "🔍 To analyze a PDF and diagnose form fields:"
echo "  ./analyze_pdf.sh your_file.pdf"
echo ""
echo "📚 Documentation available at:"
echo "  http://localhost:8000/docs"
echo ""
echo "💡 To deactivate the virtual environment:"
echo "  deactivate"
echo "" 