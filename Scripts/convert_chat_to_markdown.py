"""
Convert GitHub Copilot Chat JSON export to readable Markdown format.
"""

import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional


def convert_chat_to_markdown(json_file_path: str, output_file_path: Optional[str] = None):
    """
    Convert GitHub Copilot chat JSON export to readable markdown.

    Args:
        json_file_path: Path to the JSON chat export file
        output_file_path: Optional output path for markdown file
    """
    # Read the JSON file
    with open(json_file_path, 'r', encoding='utf-8') as f:
        chat_data = json.load(f)

    # Prepare output file path
    if output_file_path is None:
        json_path = Path(json_file_path)
        output_file_path = str(
            json_path.parent / f"{json_path.stem}_converted.md")

    # Start building markdown content
    markdown_lines = []

    # Add header
    markdown_lines.append("# GitHub Copilot Chat Session")
    markdown_lines.append(
        f"\n**Date:** {datetime.now().strftime('%B %d, %Y')}")
    markdown_lines.append(
        f"\n**User:** {chat_data.get('requesterUsername', 'Unknown')}")
    markdown_lines.append(
        f"\n**Assistant:** {chat_data.get('responderUsername', 'GitHub Copilot')}")
    markdown_lines.append("\n---\n")

    # Process each request-response pair
    requests = chat_data.get('requests', [])

    for idx, request_data in enumerate(requests, 1):
        # Extract user message
        message = request_data.get('message', {})
        user_text = message.get('text', '')

        # Add user prompt
        markdown_lines.append(f"\n## Interaction {idx}\n")
        markdown_lines.append(f"### 👤 User\n")
        markdown_lines.append(f"{user_text}\n")

        # Extract assistant response (it's a list, not a dict)
        response = request_data.get('response', [])

        if response and isinstance(response, list):
            markdown_lines.append(f"\n### 🤖 Assistant\n")

            for item in response:
                if isinstance(item, dict):
                    # Handle different content types
                    kind = item.get('kind')
                    value = item.get('value', '')

                    if kind == 'markdownContent' or kind is None:
                        # Regular text/markdown content
                        if value:
                            markdown_lines.append(f"{value}\n")
                    elif kind == 'command':
                        command_info = value
                        markdown_lines.append(
                            f"**Command:** `{command_info}`\n")
                    elif kind == 'textEditGroup':
                        markdown_lines.append(f"\n*[File edits performed]*\n")
                    elif kind == 'codeblockUri':
                        uri = item.get('uri', {})
                        path = uri.get('fsPath', 'Unknown file')
                        markdown_lines.append(f"**File:** `{path}`\n")
                    elif kind == 'progressMessage':
                        markdown_lines.append(f"*{value}*\n")
                    elif kind == 'toolInvocationSerialized':
                        # Tool usage messages
                        invocation_msg = item.get('invocationMessage', {})
                        if isinstance(invocation_msg, dict):
                            tool_msg = invocation_msg.get('value', '')
                            if tool_msg:
                                markdown_lines.append(f"\n> 🔧 {tool_msg}\n")
                        elif isinstance(invocation_msg, str):
                            markdown_lines.append(f"\n> 🔧 {invocation_msg}\n")
                    elif kind == 'inlineReference':
                        # Skip inline references (they're handled in the text)
                        pass
                    elif kind == 'prepareToolInvocation':
                        # Skip preparation messages
                        pass
                    elif kind == 'mcpServersStarting':
                        # Skip MCP server messages
                        pass
                    else:
                        # Default: just print the value if it exists
                        if value:
                            markdown_lines.append(f"{value}\n")
                elif isinstance(item, str):
                    markdown_lines.append(f"{item}\n")

        markdown_lines.append("\n---\n")

    # Write to output file
    output_path = Path(output_file_path)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(markdown_lines))

    print(f"✅ Conversion complete!")
    print(f"📄 Input: {json_file_path}")
    print(f"📝 Output: {output_file_path}")
    print(f"📊 Total interactions: {len(requests)}")

    return output_file_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(
            "Usage: python convert_chat_to_markdown.py <json_file_path> [output_file_path]")
        sys.exit(1)

    json_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    convert_chat_to_markdown(json_file, output_file)
