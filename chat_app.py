#!/usr/bin/env python3
"""
CA IDMS Knowledge Base Chat Application

A simple Streamlit chat interface powered by AWS Bedrock and your Kendra knowledge base.
"""
import os
import json
import streamlit as st
import boto3
from botocore.exceptions import ClientError

# Configuration
KNOWLEDGE_BASE_ID = "A6GV5UMXC2"
MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"  # Claude 3 Sonnet (direct foundation model)
AWS_REGION = "us-east-1"

# Initialize AWS clients
@st.cache_resource
def get_bedrock_client():
    """Initialize Bedrock Agent Runtime client."""
    return boto3.client(
        service_name="bedrock-agent-runtime",
        region_name=AWS_REGION
    )

def retrieve_and_generate(query: str, session_id: str = None) -> dict:
    """
    Query the knowledge base and generate a response using Claude.

    Args:
        query: User's question
        session_id: Optional session ID for conversation continuity

    Returns:
        dict with 'response', 'citations', and 'session_id'
    """
    client = get_bedrock_client()

    # Build correct ARN based on model type
    if MODEL_ID.startswith("us.") or MODEL_ID.startswith("global."):
        # Inference profile
        model_arn = f"arn:aws:bedrock:{AWS_REGION}::inference-profile/{MODEL_ID}"
    else:
        # Direct model
        model_arn = f"arn:aws:bedrock:{AWS_REGION}::foundation-model/{MODEL_ID}"

    request_params = {
        "input": {"text": query},
        "retrieveAndGenerateConfiguration": {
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
    }

    # Add session ID if continuing a conversation
    if session_id:
        request_params["sessionId"] = session_id

    try:
        response = client.retrieve_and_generate(**request_params)

        return {
            "response": response["output"]["text"],
            "citations": response.get("citations", []),
            "session_id": response.get("sessionId")
        }
    except ClientError as e:
        error_message = str(e)
        if "AccessDeniedException" in error_message:
            return {
                "response": "⚠️ AWS credentials not found or insufficient permissions. Please configure your AWS credentials.",
                "citations": [],
                "session_id": None
            }
        else:
            return {
                "response": f"❌ Error: {error_message}",
                "citations": [],
                "session_id": None
            }

def retrieve_only(query: str, max_results: int = 5) -> list:
    """
    Retrieve relevant documents without generation (for debugging/exploration).

    Args:
        query: Search query
        max_results: Number of results to return

    Returns:
        List of retrieved documents with scores
    """
    client = get_bedrock_client()

    try:
        response = client.retrieve(
            knowledgeBaseId=KNOWLEDGE_BASE_ID,
            retrievalQuery={"text": query},
            retrievalConfiguration={
                "vectorSearchConfiguration": {
                    "numberOfResults": max_results
                }
            }
        )

        return response.get("retrievalResults", [])
    except ClientError as e:
        st.error(f"Retrieval error: {e}")
        return []

def format_citations(citations: list) -> str:
    """Format citations into a readable string."""
    if not citations:
        return ""

    formatted = "\n\n**📚 Sources:**\n"
    seen_sources = set()

    for i, citation in enumerate(citations, 1):
        if "retrievedReferences" in citation:
            for ref in citation["retrievedReferences"]:
                location = ref.get("location", {})
                s3_location = location.get("s3Location", {})
                uri = s3_location.get("uri", "Unknown source")

                # Extract filename from S3 URI
                filename = uri.split("/")[-1] if "/" in uri else uri

                if filename not in seen_sources:
                    seen_sources.add(filename)
                    formatted += f"{len(seen_sources)}. `{filename}`\n"

    return formatted

# Streamlit App Configuration
st.set_page_config(
    page_title="CA IDMS Knowledge Base",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar
with st.sidebar:
    st.title("⚙️ Settings")

    st.markdown(f"""
    **Knowledge Base ID:**
    `{KNOWLEDGE_BASE_ID}`

    **Model:**
    Claude 3 Sonnet

    **Region:**
    {AWS_REGION}
    """)

    st.divider()

    mode = st.radio(
        "Mode",
        ["Chat (Q&A)", "Retrieve Only"],
        help="Chat mode generates answers. Retrieve Only shows raw search results."
    )

    if mode == "Retrieve Only":
        max_results = st.slider("Number of results", 1, 10, 5)

    st.divider()

    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.session_state.session_id = None
        st.rerun()

    st.divider()

    st.markdown("""
    ### 💡 Sample Questions

    - What is CA IDMS?
    - How do I perform database backup in IDMS?
    - Explain DML programming in IDMS
    - What are the security features?
    - How to troubleshoot IDMS errors?
    """)

# Main App
st.title("📚 CA IDMS Knowledge Base Chat")
st.markdown("Ask questions about CA IDMS documentation and get AI-powered answers with citations.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = None

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "citations" in message and message["citations"]:
            with st.expander("📚 View Sources"):
                st.markdown(message["citations"])

# Chat input
if prompt := st.chat_input("Ask a question about CA IDMS..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            if mode == "Chat (Q&A)":
                # Use retrieve and generate
                result = retrieve_and_generate(
                    prompt,
                    session_id=st.session_state.session_id
                )

                response_text = result["response"]
                citations_text = format_citations(result["citations"])

                # Update session ID for conversation continuity
                if result["session_id"]:
                    st.session_state.session_id = result["session_id"]

                # Display response
                st.markdown(response_text)

                # Display citations in expander
                if citations_text:
                    with st.expander("📚 View Sources"):
                        st.markdown(citations_text)

                # Add to chat history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response_text,
                    "citations": citations_text
                })

            else:  # Retrieve Only mode
                results = retrieve_only(prompt, max_results)

                if results:
                    response_text = f"Found {len(results)} relevant documents:\n\n"

                    for i, result in enumerate(results, 1):
                        score = result.get("score", 0)
                        content = result.get("content", {}).get("text", "")
                        location = result.get("location", {}).get("s3Location", {}).get("uri", "Unknown")
                        filename = location.split("/")[-1] if "/" in location else location

                        response_text += f"**{i}. {filename}** (Score: {score:.2f})\n"
                        response_text += f"```\n{content[:300]}...\n```\n\n"

                    st.markdown(response_text)

                    # Add to chat history
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response_text
                    })
                else:
                    st.warning("No results found.")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666; font-size: 0.9em;'>
    Powered by AWS Bedrock Knowledge Base | Claude 3 Sonnet | Amazon Kendra
</div>
""", unsafe_allow_html=True)
