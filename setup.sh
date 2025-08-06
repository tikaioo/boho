#!/bin/bash

echo "🚀 Setting up Cursor Usage Report Generator"
echo "==========================================="

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first:"
    echo "   Visit: https://www.python.org/downloads/"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if pip3 is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3 first."
    exit 1
fi

echo "✅ pip3 found"

# No dependencies to install - script uses standard library only
echo "✅ No external dependencies required - using Python standard library"

# Make the Python script executable
chmod +x cursor_usage_report.py

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "Next steps:"
echo "1. Get your API key from: https://cursor.com/dashboard → Settings → Cursor Admin API Keys"
echo "2. Run the report:"
echo "   python3 cursor_usage_report.py --api-key YOUR_API_KEY --days 30"
echo ""
echo "Or set environment variable for better security:"
echo "   export CURSOR_API_KEY=your_api_key_here"
echo "   python3 cursor_usage_report.py --days 30"
echo ""
echo "For help: python3 cursor_usage_report.py --help"