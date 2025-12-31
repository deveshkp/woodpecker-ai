#!/bin/bash

# GridPulse AI - Development Environment Setup Script

echo "🚀 Setting up GridPulse AI development environment..."

# Create virtual environment
echo "📦 Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "✅ Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📚 Installing Python dependencies..."
pip install -r requirements.txt

# Verify installations
echo "🔍 Verifying installations..."
python -c "import confluent_kafka; print('✅ confluent-kafka installed')"
python -c "from google.cloud import storage; print('✅ google-cloud-storage installed')"
python -c "from google.cloud import bigquery; print('✅ google-cloud-bigquery installed')"
python -c "from google.cloud import aiplatform; print('✅ google-cloud-aiplatform installed')"

echo ""
echo "✨ Setup complete!"
echo ""
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To verify your .env configuration, run:"
echo "  python -c 'from dotenv import load_dotenv; load_dotenv(); import os; print(\"GCP Project:\", os.getenv(\"GCP_PROJECT_ID\"))'"
echo ""
