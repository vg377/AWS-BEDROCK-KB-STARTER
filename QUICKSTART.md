# Quick Start Guide

Get your CA IDMS Knowledge Base applications running in 5 minutes!

## 🎯 What You'll Get

1. **Chat Application**: Web-based Q&A interface for CA IDMS documentation
2. **MCP Server**: Integration with Claude Desktop for direct access to docs

## ⚡ Quick Setup (Chat Application)

### 1. Install Dependencies
```bash
./setup.sh
```

### 2. Start the Chat App
```bash
streamlit run chat_app.py
```

The app will open in your browser at `http://localhost:8501`

### 3. Try It Out!

Ask questions like:
- "What is CA IDMS?"
- "How do I perform database backup in IDMS?"
- "Explain DML programming with examples"

That's it! 🎉

---

## 🔧 MCP Server Setup (Optional)

Want Claude Desktop to access your CA IDMS docs directly? Follow these steps:

### 1. Install MCP Dependencies
```bash
pip3 install -r requirements-mcp.txt
```

**Note**: If MCP package is not available via pip, install from source:
```bash
pip3 install git+https://github.com/modelcontextprotocol/python-sdk.git
```

### 2. Configure Claude Desktop

**Location of config file:**
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%/Claude/claude_desktop_config.json`

**Add this configuration:**
```json
{
  "mcpServers": {
    "ca-idms-kb": {
      "command": "python3",
      "args": [
        "/FULL/PATH/TO/mcp_server.py"
      ],
      "env": {
        "AWS_REGION": "us-east-1"
      }
    }
  }
}
```

**Important**: Replace `/FULL/PATH/TO/` with your actual path:
```bash
# Get the full path
pwd
# Example output: /Users/gopisankar.vadivelu/Library/CloudStorage/OneDrive-Slalom/Documents/aws-bedrock-kb-starter
```

### 3. Restart Claude Desktop

After restarting, you'll see the `ca-idms-kb` tools available in Claude Desktop!

### 4. Test It

In Claude Desktop, try:
```
Search the CA IDMS docs for information about database security features
```

Claude will use the `search_idms_docs` tool automatically!

---

## 🧪 Testing Your Setup

### Test the Knowledge Base Directly
```bash
aws bedrock-agent-runtime retrieve \
  --knowledge-base-id A6GV5UMXC2 \
  --retrieval-query text="What is CA IDMS?" \
  --region us-east-1
```

### Test Chat App Features

**Chat Mode** (Default):
- Ask questions in natural language
- Get AI-generated answers with citations
- Conversation history maintained

**Retrieve Only Mode** (Sidebar):
- See raw search results
- View relevance scores
- Explore what's in the docs

---

## ❓ Troubleshooting

### Chat App Issues

**"No module named 'streamlit'"**
```bash
pip3 install -r requirements-chat.txt
```

**"AccessDeniedException"**
```bash
aws sso login
# or
aws configure
```

**Slow responses on first query**
- Normal! Kendra warms up on first use
- Subsequent queries are much faster

### MCP Server Issues

**MCP server not appearing in Claude Desktop**
1. Check config file path is correct
2. Verify absolute path to `mcp_server.py`
3. Restart Claude Desktop completely
4. Check logs: `~/Library/Logs/Claude/mcp*.log`

**"No module named 'mcp'"**
```bash
pip3 install git+https://github.com/modelcontextprotocol/python-sdk.git
```

**AWS credential errors**
```bash
aws sso login
# Credentials must be in default profile or set AWS_PROFILE env var
```

---

## 📊 Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Your Applications                        │
├─────────────────────────┬───────────────────────────────────┤
│   Chat Application      │      MCP Server                   │
│   (Streamlit)          │      (Claude Desktop)              │
│                        │                                    │
│   • Web UI             │      • search_idms_docs            │
│   • Conversation       │      • ask_idms_question           │
│   • Citations          │      • Direct integration          │
└─────────────┬───────────┴───────────────┬───────────────────┘
              │                           │
              └───────────┬───────────────┘
                          │
                          ▼
              ┌─────────────────────────┐
              │   AWS Bedrock API       │
              │   • retrieve()          │
              │   • retrieve_and_       │
              │     generate()          │
              └─────────┬───────────────┘
                        │
                        ▼
              ┌─────────────────────────┐
              │  Bedrock Knowledge Base │
              │  ID: A6GV5UMXC2        │
              └─────────┬───────────────┘
                        │
                        ▼
              ┌─────────────────────────┐
              │   Amazon Kendra Index   │
              │   47 Documents          │
              │   44.7 MB Content       │
              └─────────┬───────────────┘
                        │
                        ▼
              ┌─────────────────────────┐
              │      Amazon S3          │
              │   CA IDMS PDFs          │
              │   (staged/)             │
              └─────────────────────────┘
```

---

## 🎓 Sample Questions

### General Information
```
- What is CA IDMS and what are its main components?
- Explain the architecture of IDMS
- What are the key features of IDMS?
```

### Administration
```
- How do I perform database backup and recovery?
- What are the security features in IDMS?
- How to configure IDMS for optimal performance?
```

### Development
```
- Explain DML programming in IDMS with examples
- How do I use the IDMS data dictionary?
- What are the best practices for schema design?
```

### Troubleshooting
```
- Common IDMS error messages and solutions
- How to debug IDMS performance issues?
- What tools are available for monitoring IDMS?
```

---

## 📈 Next Steps

### Enhance Your Setup
- **Add more documents**: Drop PDFs in `staged/`, run `make stage && make sync`
- **Deploy to production**: See README.md for AWS App Runner deployment
- **Monitor usage**: Set up CloudWatch dashboards
- **Collect feedback**: Add rating system to chat app

### Integrate with Your Workflow
- **Slack bot**: Expose as a Slack command
- **API service**: Build REST API for team tools
- **CI/CD integration**: Auto-answer common questions in PRs
- **Documentation site**: Embed chat widget in your docs

### Advanced Features
- **Hybrid search**: Combine semantic + keyword search
- **Multi-language**: Add translation layer
- **Fine-tuning**: Optimize based on query logs
- **Analytics**: Track popular topics and gaps

---

## 📚 Documentation

- **Full Setup Guide**: [APPLICATIONS.md](APPLICATIONS.md)
- **Project README**: [README.md](README.md)
- **Infrastructure**: [cfn/cfn_kendra.yml](cfn/cfn_kendra.yml)

---

## 🆘 Need Help?

1. Check [APPLICATIONS.md](APPLICATIONS.md) for detailed troubleshooting
2. Verify AWS credentials: `aws sts get-caller-identity`
3. Check Kendra status: `make sync`
4. Review CloudWatch logs

---

**Ready to go?** Run `./setup.sh` and then `streamlit run chat_app.py`! 🚀
