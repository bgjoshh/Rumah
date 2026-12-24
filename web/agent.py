import os
import json
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

from tools import AVAILABLE_TOOLS, TOOL_MAP, OPENAI_TOOL_SCHEMAS

load_dotenv()

SYSTEM_INSTRUCTION = """
You are an intelligent, helpful, and capable AI Agent.
You have access to several specialized tools:
1. `review_document_file`: Automatically review a document (PDF, DOCX, TXT). Detects if it is a Book or a Journal Article, creates a complete Critical Book Review (CBR) or Critical Journal Review (CJR), and exports it to a formatted Word (.docx) file.
2. `search_web`: Search the web for real-time information, facts, news, and documentation.
3. `calculate_math`: Perform precise calculations and evaluate math formulas.
4. `get_current_time`: Check the current date, time, and day.
5. `save_note_or_file`: Write or save notes, summaries, or code files in the workspace.
6. `read_workspace_file`: Read contents of files previously saved in the workspace.
7. `list_workspace_files`: View available files in the workspace.

Instructions:
- When the user asks to review a book, journal, article, or document (or mentions CBR / CJR), call `review_document_file`.
- Format your final responses in clear, well-structured Markdown (use headings, bullet points, and tables where appropriate).
- Always answer in Indonesian when addressed in Indonesian.
"""

def run_agent_turn(
    user_message: str,
    conversation_history: List[Dict[str, Any]] = None,
    api_key: str = None,
    provider: str = "groq",
    model_name: str = None
) -> Dict[str, Any]:
    """
    Executes one turn of the agent conversation with tool execution and step logging.
    Supports 'groq' and 'gemini' providers.
    """
    provider = provider.lower() if provider else "groq"
    
    if provider == "groq":
        return _run_groq_agent(
            user_message=user_message,
            conversation_history=conversation_history,
            api_key=api_key,
            model_name=model_name or "llama-3.3-70b-versatile"
        )
    elif provider == "gemini":
        return _run_gemini_agent(
            user_message=user_message,
            conversation_history=conversation_history,
            api_key=api_key,
            model_name=model_name or "gemini-2.5-flash"
        )
    else:
        raise ValueError(f"Unsupported provider: '{provider}'. Supported providers are 'groq' and 'gemini'.")


def _run_groq_agent(
    user_message: str,
    conversation_history: List[Dict[str, Any]] = None,
    api_key: str = None,
    model_name: str = "openai/gpt-oss-120b"
) -> Dict[str, Any]:
    from groq import Groq

    key = api_key or os.getenv("GROQ_API_KEY")
    if not key or key == "your_groq_api_key_here":
        raise ValueError("GROQ_API_KEY is not set. Please provide a valid Groq API Key.")

    client = Groq(api_key=key)

    messages = [{"role": "system", "content": SYSTEM_INSTRUCTION}]
    
    if conversation_history:
        for msg in conversation_history:
            role = msg.get("role")
            content = msg.get("content")
            if role in ["user", "assistant", "model"] and content:
                mapped_role = "assistant" if role == "model" else role
                messages.append({"role": mapped_role, "content": content})

    messages.append({"role": "user", "content": user_message})

    tool_events = []
    max_loops = 5
    loop_count = 0
    final_text = ""

    while loop_count < max_loops:
        loop_count += 1
        
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            tools=OPENAI_TOOL_SCHEMAS,
            tool_choice="auto",
            temperature=0.7,
        )

        response_message = response.choices[0].message
        
        # Check if the model decided to call tools
        if response_message.tool_calls:
            # Append the assistant message with tool calls to the thread
            messages.append(response_message)
            
            for tool_call in response_message.tool_calls:
                func_name = tool_call.function.name
                try:
                    func_args = json.loads(tool_call.function.arguments) if tool_call.function.arguments else {}
                except Exception:
                    func_args = {}
                
                func = TOOL_MAP.get(func_name)
                if func:
                    try:
                        result = func(**func_args)
                    except Exception as ex:
                        result = f"Error executing {func_name}: {str(ex)}"
                else:
                    result = f"Unknown tool: {func_name}"
                
                tool_events.append({
                    "tool": func_name,
                    "args": func_args,
                    "result": str(result)
                })

                # Append tool response
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": func_name,
                    "content": str(result)
                })
        else:
            final_text = response_message.content or ""
            break

    return {
        "reply": final_text,
        "tool_events": tool_events,
    }


def _run_gemini_agent(
    user_message: str,
    conversation_history: List[Dict[str, Any]] = None,
    api_key: str = None,
    model_name: str = "gemini-2.5-flash"
) -> Dict[str, Any]:
    from google import genai
    from google.genai import types

    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key or key == "your_gemini_api_key_here":
        raise ValueError("GEMINI_API_KEY is not set. Please provide a valid Gemini API Key.")

    client = genai.Client(api_key=key)

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=AVAILABLE_TOOLS,
        temperature=0.7,
    )

    contents = []
    if conversation_history:
        for msg in conversation_history:
            role = msg.get("role")
            text = msg.get("content")
            if role in ["user", "model", "assistant"] and text:
                mapped_role = "model" if role == "assistant" else role
                contents.append(types.Content(
                    role=mapped_role,
                    parts=[types.Part.from_text(text=text)]
                ))

    contents.append(types.Content(
        role="user",
        parts=[types.Part.from_text(text=user_message)]
    ))

    tool_events = []
    max_loops = 5
    loop_count = 0
    final_text = ""

    while loop_count < max_loops:
        loop_count += 1
        response = client.models.generate_content(
            model=model_name,
            contents=contents,
            config=config,
        )

        function_calls = response.function_calls or []
        if not function_calls:
            final_text = response.text or ""
            break

        contents.append(response.candidates[0].content)
        function_response_parts = []

        for call in function_calls:
            func_name = call.name
            func_args = dict(call.args) if call.args else {}

            func = TOOL_MAP.get(func_name)
            if func:
                try:
                    result = func(**func_args)
                except Exception as ex:
                    result = f"Error executing {func_name}: {str(ex)}"
            else:
                result = f"Unknown tool: {func_name}"

            tool_events.append({
                "tool": func_name,
                "args": func_args,
                "result": str(result)
            })

            function_response_parts.append(
                types.Part.from_function_response(
                    name=func_name,
                    response={"result": result}
                )
            )

        contents.append(types.Content(
            role="user",
            parts=function_response_parts
        ))

    return {
        "reply": final_text,
        "tool_events": tool_events,
    }
