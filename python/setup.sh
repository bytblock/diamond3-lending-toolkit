#!/bin/bash
# Diamond 3 Lending Toolkit - Python Setup Script

set -e

echo "======================================"
echo "Diamond 3 Lending Toolkit - Setup"
echo "======================================"
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✅ Python version: $PYTHON_VERSION"

# Check if we're in the python directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Please run this script from the python/ directory"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment already exists. Skipping."
else
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip --quiet

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt --quiet
echo "✅ Dependencies installed"

# Create .env file if it doesn't exist
echo ""
if [ -f ".env" ]; then
    echo "⚠️  .env file already exists. Skipping."
else
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file and add your:"
    echo "   - RPC_URL (Alchemy/Infura/Private RPC)"
    echo "   - PRIVATE_KEY (Keep this secure!)"
fi

# Check directory structure
echo ""
echo "Checking directory structure..."
DIRS=("contracts" "contracts/abis" "scripts" "utils")
for dir in "${DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo "  ✅ $dir/"
    else
        echo "  ❌ $dir/ (missing)"
    fi
done

# List available scripts
echo ""
echo "Available scripts:"
echo "  📊 monitor.py      - Monitor lending positions"
echo "  💰 deposit.py      - Deposit assets to protocols"
echo "  🏦 borrow.py       - Borrow assets from protocols"
echo "  💸 repay.py        - Repay borrowed assets"
echo "  📤 withdraw.py     - Withdraw supplied assets"
echo "  ⚡ flash_loan.py   - Execute flash loans"
echo "  🔨 liquidate.py    - Liquidate positions"
echo ""

# Test import
echo "Testing imports..."
python3 -c "import web3; from dotenv import load_dotenv; from rich.console import Console" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✅ All imports successful"
else
    echo "❌ Import test failed. Check dependencies."
    exit 1
fi

echo ""
echo "======================================"
echo "✅ Setup complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "  1. Edit .env file with your RPC and private key"
echo "  2. Activate virtual environment: source venv/bin/activate"
echo "  3. Run a script: python scripts/monitor.py"
echo ""
echo "Quick reference:"
echo "  - Read QUICKSTART.md for quick start guide"
echo "  - Read USAGE.md for detailed examples"
echo "  - Read README.md for architecture details"
echo ""
