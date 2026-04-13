#!/bin/bash
# Quick setup script for CA IDMS Knowledge Base applications

set -e

echo "🚀 Setting up CA IDMS Knowledge Base applications..."
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"

# Check AWS CLI
if ! command -v aws &> /dev/null; then
    echo "⚠️  AWS CLI not found. Please install it first."
    exit 1
fi

echo "✓ AWS CLI found: $(aws --version)"

# Check AWS credentials
if ! aws sts get-caller-identity &> /dev/null; then
    echo "⚠️  AWS credentials not configured. Please run 'aws sso login' or 'aws configure'"
    exit 1
fi

echo "✓ AWS credentials configured"

# Install Python dependencies for chat app
echo ""
echo "📦 Installing Python dependencies for chat application..."
pip3 install -r requirements-chat.txt --quiet

echo "✓ Chat app dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created (edit if needed)"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo ""
echo "1️⃣  Start the chat application:"
echo "   python3 -m streamlit run chat_app.py"
echo ""
echo "2️⃣  (Optional) Set up MCP server for Claude Desktop:"
echo "   pip3 install -r requirements-mcp.txt"
echo "   See APPLICATIONS.md for detailed MCP setup instructions"
echo ""
echo "📖 Full documentation: See APPLICATIONS.md"
echo ""
