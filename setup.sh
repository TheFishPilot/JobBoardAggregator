#!/bin/bash

# Job Board Aggregator Setup and Run Script

echo "🕷️  Setting up Job Board Aggregator..."

# Check Python version
python_version=$(python3 --version 2>&1 | grep -o '3\.[0-9]*')
if [[ -z $python_version ]]; then
    echo "❌ Error: Python 3.7+ required"
    exit 1
fi

echo "✅ Python version: $(python3 --version)"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p output logs httpcache

# Check environment variables
echo "🔧 Checking configuration..."

if [ -z "$DATABASE_URL" ]; then
    echo "⚠️  Warning: DATABASE_URL not set, using SQLite"
    echo "   Set it with: export DATABASE_URL=postgresql://user:pass@localhost/jobs"
else
    echo "✅ DATABASE_URL is set"
fi

# Test installation
echo "🧪 Testing installation..."
python -c "import scrapy, thefuzz, sqlalchemy, pandas; print('✅ All dependencies installed successfully')"

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Usage:"
echo "1. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Run all spiders:"
echo "   python -m job_aggregator.runner"
echo ""
echo "3. Run specific spiders:"
echo "   python -m job_aggregator.runner --spiders indeed remoteok"
echo ""
echo "4. Custom settings:"
echo "   python -m job_aggregator.runner --similarity-threshold 90 --delay 3"
echo ""
echo "5. View results:"
echo "   ls -la output/"
echo ""
echo "📖 For more information, see README.md"