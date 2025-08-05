#!/bin/bash

# Cleanup script for PDF Text Extractor API

echo "🧹 Cleaning up PDF Text Extractor API project"
echo "=============================================="

# Function to confirm action
confirm_action() {
    local message="$1"
    echo -n "$message (y/n): "
    read -r response
    if [[ $response =~ ^[Yy]$ ]]; then
        return 0
    else
        return 1
    fi
}

# Deactivate virtual environment if active
if [[ "$VIRTUAL_ENV" != "" ]]; then
    echo "🔧 Deactivating active virtual environment..."
    deactivate
    echo "✅ Virtual environment deactivated"
fi

# Remove virtual environment
if [ -d "venv" ]; then
    if confirm_action "Remove virtual environment (venv/)?"; then
        echo "🗑️  Removing virtual environment..."
        rm -rf venv
        echo "✅ Virtual environment removed"
    else
        echo "⏭️  Skipping virtual environment removal"
    fi
else
    echo "ℹ️  No virtual environment found to remove"
fi

# Remove generated files
echo "🗑️  Removing generated files..."

# Convenience scripts
for script in activate_env.sh run_api.sh test_api.sh; do
    if [ -f "$script" ]; then
        rm -f "$script"
        echo "✅ Removed: $script"
    fi
done

# Result files
for file in extraction_result.json test_results/ logs/ temp/ uploads/; do
    if [ -e "$file" ]; then
        rm -rf "$file"
        echo "✅ Removed: $file"
    fi
done

# Compiled Python files
find . -name "*.pyc" -delete 2>/dev/null
find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null
echo "✅ Compiled Python files removed"

# Temporary files
find . -name "*.tmp" -delete 2>/dev/null
find . -name "*.log" -delete 2>/dev/null
echo "✅ Temporary files removed"

echo ""
echo "🎉 Cleanup completed!"
echo ""
echo "To reinstall the project:"
echo "  ./install.sh"
echo "" 