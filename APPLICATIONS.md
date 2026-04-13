# Applications Guide

This guide explains how to use the chat application and MCP server built on top of your CA IDMS Knowledge Base.

## 📱 1. Chat Application

A web-based chat interface powered by Streamlit that lets you ask questions about CA IDMS documentation.

### Features
- 💬 Natural language Q&A
- 📚 Automatic source citations
- 🔍 Retrieve-only mode for exploration
- 💾 Conversation history
- ⚡ Fast responses using Claude 3.5 Sonnet

### Installation

```bash
# Install dependencies
pip3 install -r requirements.txt

# Verify AWS credentials are configured
aws sts get-caller-identity
```

### Running the Chat App

```bash
# Start the Streamlit app
streamlit run chat_app.py

# Or with custom port
streamlit run chat_app.py --server.port 8080
```

The app will open in your browser at `http://localhost:8501`

### Usage Tips

**Chat Mode (Default)**
- Ask natural language questions
- Get AI-generated answers with citations
- Maintains conversation context
- Best for: Getting comprehensive answers

**Retrieve Only Mode**
- Returns raw search results
- Shows relevance scores
- No AI generation, just retrieval
- Best for: Exploring what's in the docs

**Sample Questions**
```
- What is CA IDMS and what are its main features?
- How do I perform database backup and recovery in IDMS?
- Explain DML programming in IDMS with examples
- What are the security features available in IDMS?
- How to troubleshoot common IDMS error messages?
- What is the difference between IDMS/DB and IDMS/DC?
```

### Configuration

Edit `chat_app.py` to customize:
- `KNOWLEDGE_BASE_ID`: Your KB ID (default: A6GV5UMXC2)
- `MODEL_ID`: Claude model to use
- `AWS_REGION`: AWS region (default: us-east-1)

### Troubleshooting

**"AccessDeniedException"**
- Run `aws sso login` or configure AWS credentials
- Ensure your IAM user/role has `bedrock:InvokeModel` and `bedrock:Retrieve` permissions

**"No results found"**
- Try rephrasing your question
- Check if documents are indexed: `aws kendra describe-index --id c1815dc9-f274-45e8-a89a-297b447c752c`

**Slow responses**
- Kendra may be warming up (first query is slower)
- Check your network connection
- Consider reducing `numberOfResults` in the code

---

## 🔧 2. MCP Server

Exposes your knowledge base as an MCP server, allowing Claude Desktop or Claude Code to query CA IDMS docs directly.

### Features
- 🔍 **search_idms_docs**: Search documentation with relevance scores
- 💡 **ask_idms_question**: Get AI-generated answers with citations
- 🚀 Works in Claude Desktop and Claude Code
- 📖 Direct access to 47 indexed CA IDMS documents

### Installation for Claude Desktop

1. **Install dependencies:**
   ```bash
   pip3 install -r requirements.txt
   ```

2. **Locate Claude Desktop config:**
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%/Claude/claude_desktop_config.json`

3. **Add MCP server to config:**
   
   Open the config file and add:
   ```json
   {
     "mcpServers": {
       "ca-idms-kb": {
         "command": "python3",
         "args": [
           "/Users/gopisankar.vadivelu/Library/CloudStorage/OneDrive-Slalom/Documents/aws-bedrock-kb-starter/mcp_server.py"
         ],
         "env": {
           "AWS_REGION": "us-east-1"
         }
       }
     }
   }
   ```

   **Important**: Replace the path with the actual full path to your `mcp_server.py` file.

4. **Restart Claude Desktop**

### Installation for Claude Code

1. **Install dependencies:**
   ```bash
   pip3 install -r requirements.txt
   ```

2. **Add to Claude Code settings:**
   
   In VS Code, open Claude Code settings (`Cmd+Shift+P` → "Claude Code: Open Settings")
   
   Add the MCP server configuration to your `mcp` section.

### Using the MCP Server

Once configured, you can use these tools in Claude Desktop/Code:

**Search CA IDMS Documentation**
```
Search the IDMS docs for information about database backup procedures
```

**Ask Questions**
```
Use the IDMS knowledge base to explain how DML programming works
```

**Example Conversation**
```
You: Can you search the CA IDMS docs for security features?

Claude: [Uses search_idms_docs tool]
Based on the CA IDMS documentation, here are the key security features...

You: Tell me more about the authentication mechanisms

Claude: [Uses ask_idms_question tool]
According to the documentation, CA IDMS provides several authentication mechanisms...
```

### Available Tools

#### 1. search_idms_docs
Searches the knowledge base and returns relevant excerpts.

**Parameters:**
- `query` (string, required): Search query
- `max_results` (number, optional): Number of results (1-10, default: 5)

**Returns:** Document excerpts with relevance scores and source files

#### 2. ask_idms_question
Asks a question and gets an AI-generated answer with citations.

**Parameters:**
- `question` (string, required): Your question about CA IDMS

**Returns:** AI-generated answer with source citations

### Configuration

Edit `mcp_server.py` to customize:
- `KNOWLEDGE_BASE_ID`: Your KB ID (default: A6GV5UMXC2)
- `MODEL_ID`: Claude model for Q&A
- `AWS_REGION`: AWS region (default: us-east-1)

### Troubleshooting

**MCP server not showing up in Claude Desktop**
- Check that the path in config is absolute and correct
- Restart Claude Desktop completely
- Check logs: `~/Library/Logs/Claude/mcp*.log`

**AWS credentials errors**
- The MCP server uses your system's AWS credentials
- Run `aws configure` or `aws sso login`
- Ensure credentials are in the default profile or set `AWS_PROFILE` env var

**"Unknown tool" errors**
- Make sure you have the latest version of the `mcp` package
- Restart Claude Desktop after updating

---

## 🚀 Deployment Options

### Option 1: Deploy Chat App to AWS

**Using AWS App Runner:**
```bash
# Create a Dockerfile
cat > Dockerfile <<EOF
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY chat_app.py .
EXPOSE 8501
CMD ["streamlit", "run", "chat_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
EOF

# Build and push to ECR
aws ecr create-repository --repository-name ca-idms-chat
docker build -t ca-idms-chat .
# ... push to ECR and deploy to App Runner
```

**Using Lambda + API Gateway:**
- Use AWS Lambda Web Adapter
- Package Streamlit app
- Deploy with API Gateway

### Option 2: Share MCP Server

**Internal Team Distribution:**
1. Share `mcp_server.py` and `requirements.txt`
2. Provide installation instructions
3. Ensure team has AWS access to the knowledge base

**Package as Python Package:**
```bash
# Create setup.py and publish to internal PyPI
pip install build
python -m build
```

---

## 📊 Monitoring & Analytics

### Track Usage

**For Chat App:**
Add analytics in `chat_app.py`:
```python
import logging

logging.info(f"Query: {prompt}")
logging.info(f"Response time: {elapsed}s")
```

**For MCP Server:**
Logs are automatically captured by Claude Desktop/Code

### CloudWatch Metrics

Monitor your knowledge base:
```bash
# View Bedrock API calls
aws cloudwatch get-metric-statistics \
  --namespace AWS/Bedrock \
  --metric-name InvocationCount \
  --dimensions Name=ModelId,Value=$MODEL_ID \
  --start-time 2026-04-13T00:00:00Z \
  --end-time 2026-04-14T00:00:00Z \
  --period 3600 \
  --statistics Sum
```

### Cost Tracking

**Bedrock Costs:**
- Claude 3.5 Sonnet: $3 per 1M input tokens, $15 per 1M output tokens
- Typical query: ~1,000 input tokens, ~500 output tokens
- Cost per query: ~$0.01

**Kendra Costs:**
- Index: ~$1.25/hour for GEN_AI_ENTERPRISE_EDITION
- Queries: Included

---

## 🎯 Best Practices

### Chat Application
1. **Add rate limiting** to prevent abuse
2. **Implement user authentication** for production
3. **Cache frequent queries** to reduce costs
4. **Add feedback mechanism** to improve results
5. **Monitor token usage** to optimize costs

### MCP Server
1. **Set reasonable max_results** (5-7 is optimal)
2. **Handle AWS credential expiration** gracefully
3. **Log all queries** for debugging
4. **Version your server** for compatibility
5. **Document available tools** clearly

### General
1. **Keep knowledge base updated** with new docs
2. **Monitor retrieval quality** regularly
3. **Collect user feedback** on answer quality
4. **Test with edge cases** and unusual queries
5. **Set up alerts** for errors and high costs

---

## 🔐 Security Considerations

### Chat Application
- ✅ Use AWS IAM roles, not hardcoded credentials
- ✅ Implement authentication for production use
- ✅ Validate and sanitize user inputs
- ✅ Use HTTPS in production
- ✅ Rate limit requests
- ✅ Log access for auditing

### MCP Server
- ✅ MCP server runs locally with user's credentials (secure)
- ✅ No data sent to external services
- ✅ Audit AWS CloudTrail logs for KB access
- ✅ Use least-privilege IAM policies

### Knowledge Base
- ✅ Ensure KB only contains non-sensitive docs
- ✅ Review IAM policies regularly
- ✅ Enable CloudTrail logging
- ✅ Use VPC endpoints if required
- ✅ Implement fine-grained access control

---

## 📚 Additional Resources

- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [MCP Documentation](https://modelcontextprotocol.io/)
- [Claude API Documentation](https://docs.anthropic.com/)

---

## 🤝 Support

For issues or questions:
1. Check troubleshooting sections above
2. Review AWS CloudWatch logs
3. Check Kendra sync status: `make sync`
4. Verify AWS credentials: `aws sts get-caller-identity`

---

**Last Updated**: 2026-04-13  
**Chat App Version**: 1.0.0  
**MCP Server Version**: 1.0.0
