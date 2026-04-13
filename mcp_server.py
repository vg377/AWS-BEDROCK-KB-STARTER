#!/usr/bin/env python3
"""
CA IDMS Knowledge Base MCP Server

Exposes the CA IDMS knowledge base as an MCP server for Claude Desktop/Code.
"""
import asyncio
import sys
from typing import Any
import boto3
from botocore.exceptions import ClientError

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

# Configuration
KNOWLEDGE_BASE_ID = "A6GV5UMXC2"
AWS_REGION = "us-east-1"
MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"

# Initialize AWS client
bedrock_client = boto3.client(
    service_name="bedrock-agent-runtime",
    region_name=AWS_REGION
)

# Tool definitions
async def list_tools(
    context: Any,
    params: types.PaginatedRequestParams | None
) -> types.ListToolsResult:
    """List available tools."""
    return types.ListToolsResult(
        tools=[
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
    )

async def call_tool(
    context: Any,
    params: types.CallToolRequestParams
) -> types.CallToolResult:
    """Handle tool calls."""
    try:
        if params.name == "search_idms_docs":
            query = params.arguments.get("query")
            max_results = params.arguments.get("max_results", 5)

            result_text = await search_docs(query, max_results)

            return types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text=result_text
                    )
                ]
            )

        elif params.name == "ask_idms_question":
            question = params.arguments.get("question")

            result_text = await ask_question(question)

            return types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text=result_text
                    )
                ]
            )

        else:
            return types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text=f"Unknown tool: {params.name}"
                    )
                ],
                isError=True
            )

    except Exception as e:
        return types.CallToolResult(
            content=[
                types.TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )
            ],
            isError=True
        )

async def search_docs(query: str, max_results: int = 5) -> str:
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
            return "No relevant documents found in the CA IDMS knowledge base."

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
            output += f"{content[:500]}...\n\n" if len(content) > 500 else f"{content}\n\n"
            output += "---\n\n"

        return output

    except ClientError as e:
        return f"AWS Error: {str(e)}"
    except Exception as e:
        return f"Error searching knowledge base: {str(e)}"

async def ask_question(question: str) -> str:
    """Ask a question and get an AI-generated answer with citations."""
    try:
        # Build correct ARN based on model type
        if MODEL_ID.startswith("us.") or MODEL_ID.startswith("global."):
            model_arn = f"arn:aws:bedrock:{AWS_REGION}::inference-profile/{MODEL_ID}"
        else:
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

        return output

    except ClientError as e:
        return f"AWS Error: {str(e)}"
    except Exception as e:
        return f"Error querying knowledge base: {str(e)}"

async def main():
    """Run the MCP server."""
    # Create server
    server = Server(
        name="ca-idms-kb",
        version="1.0.0",
        description="CA IDMS Knowledge Base - Search and query CA IDMS documentation",
        on_list_tools=list_tools,
        on_call_tool=call_tool
    )

    # Run with stdio transport
    async with stdio_server() as (read_stream, write_stream):
        print("CA IDMS Knowledge Base MCP Server starting...", file=sys.stderr)
        init_options = server.create_initialization_options()
        await server.run(read_stream, write_stream, init_options)

if __name__ == "__main__":
    asyncio.run(main())
