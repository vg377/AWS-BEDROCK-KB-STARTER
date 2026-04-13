# AWS Bedrock Knowledge Base Starter

A complete setup for indexing CA IDMS documentation using Amazon Kendra and AWS Bedrock Knowledge Base.

## 📊 Current Status

**✅ Fully Deployed and Operational**

- **Bedrock Knowledge Base ID**: `A6GV5UMXC2`
- **Kendra Index ID**: `c1815dc9-f274-45e8-a89a-297b747c752c`
- **Documents Indexed**: 47 documents
- **Total Content**: 44.7 MB of searchable text
- **Region**: us-east-1
- **Stack Name**: `aws-kb-starter`

## 📚 Indexed Documentation

### CA IDMS Documentation Set
- **ca-idms-reference-19-next** (15 parts, 5,994 pages)
- **ca-idms-messages-19-0** (11 parts, 4,361 pages)
- **using** (7 parts, 2,502 pages)
- **administrating** (7 parts, 2,412 pages)
- **programming** (1 document)
- **ads-reference** (1 document)
- **integrating** (1 document)
- **navigational-dml-programming-reference** (1 document)
- **reporting** (1 document)
- **using-stig-articles** (1 document)
- **utilities** (1 document)

## 🚀 Quick Start

### Prerequisites
- AWS CLI configured with appropriate credentials
- Python 3.x (for PDF splitting utilities)
- Make

### Deploy Infrastructure
```bash
# 1. Stage documents to S3
make stage

# 2. Deploy CloudFormation stack (if not already deployed)
make deploy

# 3. Sync documents to Kendra
make sync
```

## 💬 Applications

### Chat Application
A Streamlit-based web interface for conversational Q&A with your CA IDMS documentation.

```bash
# Quick setup
./setup.sh

# Start the chat app
streamlit run chat_app.py
```

**Features:**
- Natural language Q&A powered by Claude 3 Sonnet
- Automatic source citations
- Conversation history
- Retrieve-only mode for document exploration
- Fast, responsive UI

**To start:**
```bash
python3 -m streamlit run chat_app.py
```

### MCP Server
Exposes your knowledge base as an MCP server for Claude Desktop and Claude Code.

**Installation:**
1. Run `./setup.sh` to install dependencies
2. Copy `mcp_config.json` contents to Claude Desktop config
3. Update the path to match your system
4. Restart Claude Desktop

**Available Tools:**
- `search_idms_docs`: Search documentation with relevance scores
- `ask_idms_question`: Get AI-generated answers with citations

📖 **Full guide**: See [APPLICATIONS.md](APPLICATIONS.md) for detailed setup instructions, troubleshooting, and advanced features.

### Test the Knowledge Base
```bash
# Using AWS CLI
aws bedrock-agent-runtime retrieve \
  --knowledge-base-id A6GV5UMXC2 \
  --retrieval-query text="What is CA IDMS?" \
  --region us-east-1
```

Or visit the AWS Console:
```
https://us-east-1.console.aws.amazon.com/bedrock/home?region=us-east-1#/knowledge-bases/A6GV5UMXC2
```

## 🛠️ What Was Built

### 1. Infrastructure (CloudFormation)
- **Kendra Index**: GEN_AI_ENTERPRISE_EDITION with dynamic capacity scaling
- **S3 Data Source**: Automatically syncs PDFs from S3
- **Bedrock Knowledge Base**: Connects Bedrock to Kendra
- **IAM Roles**: Proper permissions for Kendra and Bedrock services

### 2. Document Processing Pipeline
- **PDF Splitter** (`split_pdfs.py`): Automatically splits large PDFs (>400 pages) into manageable chunks
- **Scrubber**: Removes unwanted files (images, large files >50MB, .DS_Store)
- **S3 Sync**: Excludes backup files (*.original.pdf) from uploads

### 3. Automation (Makefile)
- `make clean`: Remove all S3 bucket contents
- `make scrub`: Clean unwanted files from staged directory
- `make stage`: Upload documents to S3
- `make deploy`: Deploy CloudFormation stack
- `make sync`: Trigger Kendra data source sync
- `make delete`: Delete CloudFormation stack

## 📂 Project Structure

```
.
├── README.md                    # This file
├── Makefile                     # Main automation
├── split_pdfs.py               # PDF splitting utility
├── .gitignore                  # Git exclusions
├── staged/                     # PDFs to be indexed
│   ├── *.pdf                   # Split document chunks
│   └── *.original.pdf         # Backup of original files (local only)
├── cfn/
│   ├── Makefile               # CloudFormation automation
│   └── cfn_kendra.yml         # Infrastructure template
└── .devcontainer/
    └── devcontainer.json      # Dev container config
```

## 🔧 Configuration

### Key Variables (Makefile)
- `NAME`: Project name (default: `starter`)
- `ACCOUNT_ID`: AWS account (auto-detected)
- `REGION`: AWS region (default: `us-east-1`)
- `BUCKET_NAME`: S3 bucket name pattern
- `STAGED`: Directory with PDFs (default: `staged`)

### Kendra Settings
- **Edition**: GEN_AI_ENTERPRISE_EDITION
- **Storage Capacity**: Auto-calculated based on document count/size
- **Query Capacity**: 0 (on-demand)

## 🎯 What Can Be Done Next

### Option 1: Build a Chat Application
Create a conversational AI interface using your knowledge base:
```bash
# Using Bedrock Agents with Claude
aws bedrock-agent-runtime retrieve-and-generate \
  --knowledge-base-id A6GV5UMXC2 \
  --input text="Explain IDMS database architecture"
```

**Recommended**: Build with:
- **Frontend**: React/Next.js or Streamlit
- **Backend**: Lambda + API Gateway or FastAPI
- **LLM**: Claude 3.5 Sonnet via Bedrock
- **RAG**: Your Knowledge Base (A6GV5UMXC2)

### Option 2: MCP Server Integration
Expose your knowledge base as an MCP server for Claude Desktop/Code:
- Allow Claude to query CA IDMS documentation directly
- Useful for development assistance with IDMS projects

### Option 3: API Service
Create a REST API service:
- Search endpoint for document retrieval
- Q&A endpoint for natural language queries
- Batch processing for multiple queries

### Option 4: Slack/Teams Bot
Build an enterprise bot:
- Answer CA IDMS questions in Slack/Teams
- Share documentation snippets
- Help onboard new team members

### Option 5: Add More Documents
```bash
# 1. Add PDFs to staged/ directory
cp /path/to/new-docs/*.pdf staged/

# 2. Re-run the pipeline
make stage
make sync
```

### Option 6: Enhanced Analytics
- Track popular queries
- Monitor retrieval quality
- A/B test different retrieval configurations
- Set up CloudWatch dashboards

### Option 7: Multi-Region Deployment
- Deploy to additional AWS regions
- Implement cross-region failover
- Reduce latency for global teams

### Option 8: Advanced RAG Features
- **Hybrid Search**: Combine semantic + keyword search
- **Reranking**: Implement a reranker for better results
- **Contextual Compression**: Reduce token usage
- **Citation Tracking**: Track which docs were used

### Option 9: Fine-tuning
- Collect query logs and feedback
- Fine-tune retrieval parameters
- Optimize chunk sizes
- Add custom metadata for filtering

### Option 10: Security & Compliance
- Add VPC endpoints
- Implement fine-grained access control
- Enable encryption at rest
- Set up audit logging

## 🧪 Testing Queries

Try these sample queries in the AWS Console or CLI:

```bash
# Example 1: General information
"What is CA IDMS and what are its main features?"

# Example 2: Specific functionality
"How do I perform database backup and recovery in IDMS?"

# Example 3: Programming
"Explain DML programming in IDMS"

# Example 4: Administration
"What are the security features in IDMS?"

# Example 5: Troubleshooting
"Common IDMS error messages and solutions"
```

## 🗑️ Cleanup

To remove all resources:
```bash
# Delete CloudFormation stack
make delete

# Clean S3 bucket
make clean
```

**Note**: This will delete the Kendra index and all indexed data.

## 📝 Cost Considerations

### Current Costs
- **Kendra Index**: GEN_AI_ENTERPRISE_EDITION (~$1.25/hour when active)
- **S3 Storage**: ~492 MB (~$0.01/month)
- **Data Transfer**: Minimal

### Cost Optimization Tips
1. Use Kendra's developer edition for testing (lower cost)
2. Delete the stack when not in use
3. Monitor usage with AWS Cost Explorer
4. Set up billing alerts

## 🐛 Troubleshooting

### Sync Failures
```bash
# Check CloudWatch logs
aws logs tail /aws/kendra/c1815dc9-f274-45e8-a89a-297b447c752c

# Check sync job history
aws kendra list-data-source-sync-jobs \
  --id 8746fe88-d97b-42e5-a7ca-9e144ea6cc9c \
  --index-id c1815dc9-f274-45e8-a89a-297b447c752c
```

### Large PDFs Not Indexing
Run the PDF splitter:
```bash
python3 split_pdfs.py
make stage
make sync
```

### AWS Session Expired
```bash
aws sso login
# or
aws login
```

## 📖 Resources

- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Amazon Kendra Documentation](https://docs.aws.amazon.com/kendra/)
- [Bedrock Knowledge Bases Guide](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html)

## 🤝 Contributing

To add more documents or improve the pipeline:
1. Add PDFs to `staged/` directory
2. Run `make stage && make sync`
3. Test retrieval quality
4. Adjust parameters as needed

## 📄 License

This project is provided as-is for internal use.

---

**Last Updated**: 2026-04-13  
**Knowledge Base Status**: ✅ Active  
**Documents Indexed**: 47  
**Total Pages**: ~15,000
