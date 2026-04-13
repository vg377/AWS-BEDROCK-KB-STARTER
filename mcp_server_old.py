#!/usr/bin/env python3
"""
CA IDMS Knowledge Base MCP Server

Exposes the CA IDMS knowledge base as an MCP server for Claude Desktop/Code.
"""
import json
import asyncio
from typing import Any
import boto3
from botocore.exceptions import ClientError
from mcp.server.models import InitializationOptions
from mcp.server import Server
import mcp.types as types
import mcp.server.stdio

# Configuration
KNOWLEDGE_BASE_ID = "A6GV5UMXC2"
AWS_REGION = "us-east-1"
MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"  # Claude 3 Sonnet (direct foundation model)

# Initialize AWS client
bedrock_client = boto3.client(
    service_name="bedrock-agent-runtime",
    region_name=AWS_REGION
)

# Create MCP server
app = Server("ca-idms-kb")

@app.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """List available tools."""
    return [
        types.Tool(
            name="search_idms_docs",
            description="Search CA IDMS documentation for relevant information. Returns document excerpts with relevance scores.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query or question about CA IDMS"
                    },
                    "max_results": {
                        "type": "number",
                        "description": "Maximum number of results to return (1-10)",
                        "default": 5
                    }
                },
                "required": ["query"]
            }
        ),
        types.Tool(
            name="ask_idms_question",
            description="Ask a natural language question about CA IDMS and get an AI-generated answer with citations from the documentation.",
            inputSchema={
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "Your question about CA IDMS"
                    }
                },
                "required": ["question"]
            }
        )
    ]

@app.call_tool()
async def handle_call_tool(
    name: str,
    arguments: dict[str, Any]
) -> list[types.TextContent]:
    """Handle tool execution."""

    if name == "search_idms_docs":
        return await search_docs(
            arguments.get("query"),
            arguments.get("max_results", 5)
        )

    elif name == "ask_idms_question":
        return await ask_question(arguments.get("question"))

    else:
        raise ValueError(f"Unknown tool: {name}")

async def search_docs(query: str, max_results: int = 5) -> list[types.TextContent]:
    """Search the knowledge base and return relevant documents."""
    try:
        response = bedrock_client.retrieve(
            knowledgeBaseId=KNOWLEDGE_BASE_ID,
            retrievalQuery={"text": query},
            retrievalConfiguration={
                "vectorSearchConfiguration": {
                    "numberOfResults": min(max_results, 10)
                }
            }
        )

        results = response.get("retrievalResults", [])

        if not results:
            return [types.TextContent(
                type="text",
                text="No relevant documents found in the CA IDMS knowledge base."
            )]

        # Format results
        output = f"Found {len(results)} relevant document(s) in CA IDMS documentation:\n\n"

        for i, result in enumerate(results, 1):
            score = result.get("score", 0)
            content = result.get("content", {}).get("text", "")
            location = result.get("location", {})
            s3_uri = location.get("s3Location", {}).get("uri", "Unknown source")
            filename = s3_uri.split("/")[-1] if "/" in s3_uri else s3_uri

            output += f"## Result {i} (Relevance: {score:.2f})\n"
            output += f"**Source:** {filename}\n\n"
            output += f"{content}\n\n"
            output += "---\n\n"

        return [types.TextContent(type="text", text=output)]

    except ClientError as e:
        error_msg = f"AWS Error: {str(e)}"
        return [types.TextContent(type="text", text=error_msg)]
    except Exception as e:
        error_msg = f"Error searching knowledge base: {str(e)}"
        return [types.TextContent(type="text", text=error_msg)]

async def ask_question(question: str) -> list[types.TextContent]:
    """Ask a question and get an AI-generated answer with citations."""
    try:
        # Build correct ARN based on model type
        if MODEL_ID.startswith("us.") or MODEL_ID.startswith("global."):
            # Inference profile
            model_arn = f"arn:aws:bedrock:{AWS_REGION}::inference-profile/{MODEL_ID}"
        else:
            # Direct model
            model_arn = f"arn:aws:bedrock:{AWS_REGION}::foundation-model/{MODEL_ID}"

        response = bedrock_client.retrieve_and_generate(
            input={"text": question},
            retrieveAndGenerateConfiguration={
                "type": "KNOWLEDGE_BASE",
                "knowledgeBaseConfiguration": {
                    "knowledgeBaseId": KNOWLEDGE_BASE_ID,
                    "modelArn": model_arn,
                    "retrievalConfiguration": {
                        "vectorSearchConfiguration": {
                            "numberOfResults": 5
                        }
                    }
                }
            }
        )

        answer = response["output"]["text"]
        citations = response.get("citations", [])

        # Format output with citations
        output = f"**Answer:**\n\n{answer}\n\n"

        if citations:
            output += "**Sources:**\n\n"
            seen_sources = set()

            for citation in citations:
                if "retrievedReferences" in citation:
                    for ref in citation["retrievedReferences"]:
                        location = ref.get("location", {})
                        s3_location = location.get("s3Location", {})
                        uri = s3_location.get("uri", "")
                        filename = uri.split("/")[-1] if "/" in uri else uri

                        if filename and filename not in seen_sources:
                            seen_sources.add(filename)
                            output += f"- {filename}\n"

        return [types.TextContent(type="text", text=output)]

    except ClientError as e:
        error_msg = f"AWS Error: {str(e)}"
        return [types.TextContent(type="text", text=error_msg)]
    except Exception as e:
        error_msg = f"Error querying knowledge base: {str(e)}"
        return [types.TextContent(type="text", text=error_msg)]

async def main():
    """Run the MCP server."""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="ca-idms-kb",
                server_version="1.0.0",
                capabilities=app.get_capabilities(
                    notification_options=None,
                    experimental_capabilities={}
                )
            )
        )

if __name__ == "__main__":
    asyncio.run(main())
