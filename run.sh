#!/bin/bash

# Job Board Aggregator Run Script

# Source virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment activated"
else
    echo "❌ Virtual environment not found. Run ./setup.sh first"
    exit 1
fi

# Set default values
SPIDERS=${1:-"indeed remoteok"}
SIMILARITY_THRESHOLD=${2:-85}
CONCURRENT_REQUESTS=${3:-16}
DELAY=${4:-2}
LOG_LEVEL=${5:-"INFO"}

echo "🕷️  Running Job Board Aggregator..."
echo "   Spiders: $SPIDERS"
echo "   Similarity Threshold: $SIMILARITY_THRESHOLD"
echo "   Concurrent Requests: $CONCURRENT_REQUESTS"
echo "   Delay: $DELAY seconds"
echo "   Log Level: $LOG_LEVEL"
echo ""

# Create output directory
mkdir -p output

# Run the aggregator
python -m job_aggregator.runner \
    --spiders $SPIDERS \
    --similarity-threshold $SIMILARITY_THRESHOLD \
    --concurrent-requests $CONCURRENT_REQUESTS \
    --delay $DELAY \
    --log-level $LOG_LEVEL \
    --output-dir output

echo ""
echo "✅ Aggregation completed!"
echo ""
echo "Results:"
echo "   Output directory: output/"
echo "   Log files: logs/"
echo "   Cache: httpcache/"
echo ""
echo "View results:"
echo "   ls -la output/"