#!/bin/bash
# Quick launcher for CA IDMS Chat Application

echo "🚀 Starting CA IDMS Knowledge Base Chat Application..."
echo ""
echo "Opening browser at: http://localhost:8501"
echo "Press Ctrl+C to stop the server"
echo ""

python3 -m streamlit run chat_app.py
