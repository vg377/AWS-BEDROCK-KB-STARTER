# MCP Server Setup for Claude Desktop

## Quick Setup Steps

### 1. Install Dependencies
```bash
pip3 install git+https://github.com/modelcontextprotocol/python-sdk.git
```

### 2. Locate Claude Desktop Config

Open or create this file:
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

### 3. Add Configuration

Copy and paste this into `claude_desktop_config.json`:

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

**Important**: Make sure the path in `args` matches your actual path!

### 4. Verify Your Path

Run this command to confirm the path:
```bash
ls -la "/Users/gopisankar.vadivelu/Library/CloudStorage/OneDrive-Slalom/Documents/aws-bedrock-kb-starter/mcp_server.py"
```

You should see the file listed. If not, adjust the path in the config.

### 5. Restart Claude Desktop

**Completely quit** Claude Desktop:
- Click Claude in menu bar → Quit
- Or: `Cmd + Q`

Then reopen Claude Desktop.

### 6. Verify MCP Server is Loaded

In Claude Desktop, you should see:
- A small hammer icon (🔨) or tools indicator
- When you start typing, Claude may suggest using the IDMS tools

### 7. Test the MCP Server

In Claude Desktop, try asking:

```
Can you search the CA IDMS documentation for information about database backup procedures?
```

Or:

```
Use the IDMS knowledge base to explain what DML programming is.
```

Claude should automatically use the MCP tools!

---

## Available Tools

Once set up, you'll have access to:

### 1. search_idms_docs
Searches the knowledge base and returns relevant excerpts with scores.

**Example:**
```
Search the IDMS docs for "security features"
```

### 2. ask_idms_question
Gets an AI-generated answer with citations from the documentation.

**Example:**
```
Ask the IDMS knowledge base: How do I configure backup schedules?
```

---

## Troubleshooting

### MCP Server Not Appearing

**Check 1: Verify config file location**
```bash
cat ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Check 2: Verify JSON is valid**
Use a JSON validator or run:
```bash
python3 -m json.tool ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Check 3: Check Claude logs**
```bash
tail -f ~/Library/Logs/Claude/mcp*.log
```

### "AWS credentials not found" Error

Make sure your AWS credentials are configured:
```bash
aws sts get-caller-identity
```

If not, run:
```bash
aws sso login
```

### "Module 'mcp' not found" Error

Reinstall the MCP package:
```bash
pip3 install git+https://github.com/modelcontextprotocol/python-sdk.git
```

### Path Issues

If the path has spaces, make sure it's properly quoted in the config:
```json
"args": [
  "/Users/gopisankar.vadivelu/Library/CloudStorage/OneDrive-Slalom/Documents/aws-bedrock-kb-starter/mcp_server.py"
]
```

---

## Testing from Command Line

You can test the MCP server directly:

```bash
cd /Users/gopisankar.vadivelu/Library/CloudStorage/OneDrive-Slalom/Documents/aws-bedrock-kb-starter
python3 mcp_server.py
```

Type a test message and press Enter. Press `Ctrl+C` to exit.

---

## Complete Example Session

Once configured, here's what a typical session looks like:

**You:** Can you search the IDMS docs for information about the data dictionary?

**Claude:** I'll search the CA IDMS documentation for you.
*[Uses search_idms_docs tool]*

Based on the search results, the IDMS Data Dictionary is a central repository that stores:
- Data definitions and structures
- Application program definitions
- System configuration parameters
- Relationships between data elements

**Sources:**
- ca-idms-reference-19-next-part3of15.pdf
- using-part2of7.pdf

---

## Advanced Configuration

### Use a Different AWS Profile

If you use multiple AWS profiles:

```json
{
  "mcpServers": {
    "ca-idms-kb": {
      "command": "python3",
      "args": [
        "/Users/gopisankar.vadivelu/Library/CloudStorage/OneDrive-Slalom/Documents/aws-bedrock-kb-starter/mcp_server.py"
      ],
      "env": {
        "AWS_REGION": "us-east-1",
        "AWS_PROFILE": "your-profile-name"
      }
    }
  }
}
```

### Multiple MCP Servers

You can run multiple MCP servers:

```json
{
  "mcpServers": {
    "ca-idms-kb": {
      "command": "python3",
      "args": ["/path/to/mcp_server.py"],
      "env": {"AWS_REGION": "us-east-1"}
    },
    "another-kb": {
      "command": "python3",
      "args": ["/path/to/another_server.py"],
      "env": {"AWS_REGION": "us-west-2"}
    }
  }
}
```

---

## Updating the MCP Server

If you make changes to `mcp_server.py`:

1. Save your changes
2. Restart Claude Desktop (`Cmd + Q`, then reopen)
3. Test the changes

No need to reinstall anything - Claude Desktop reloads the server on restart.

---

## Uninstalling

To remove the MCP server:

1. Open `~/Library/Application Support/Claude/claude_desktop_config.json`
2. Remove the `ca-idms-kb` entry
3. Restart Claude Desktop

---

## Need Help?

- Check logs: `~/Library/Logs/Claude/mcp*.log`
- Verify AWS access: `aws bedrock-agent-runtime retrieve --knowledge-base-id A6GV5UMXC2 --retrieval-query text="test"`
- Test Python script directly: `python3 mcp_server.py`
- Review full guide: [APPLICATIONS.md](APPLICATIONS.md)

---

**Status**: Ready to integrate with Claude Desktop
**Last Updated**: 2026-04-13
