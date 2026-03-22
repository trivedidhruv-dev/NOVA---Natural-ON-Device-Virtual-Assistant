import sqlite3
import datetime
import os
from langchain_core.tools import tool
from llm_service import LLMService

# Database helper functions
def get_db_connection():
    # Ensure the database directory exists
    os.makedirs("database", exist_ok=True)
    conn = sqlite3.connect("database/todos.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

@tool
def add_todo_tool(task: str):
    """Adds a new todo task to the database. Provide a clear description of the task."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO todos (task) VALUES (?)", (task,))
        conn.commit()
        conn.close()
        return f"✅ Task '{task}' has been registered in the system."
    except Exception as e:
        return f"❌ Error adding task: {str(e)}"

@tool
def list_todos_tool(_=None):
    """Retrieves all tasks currently listed in the database."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM todos ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return "📝 No tasks identified in the queue."

        result = "### 📋 Active Tasks Queue:\n\n"
        for row in rows:
            status_icon = "✅" if row['status'] == 'completed' else "⏳"
            status_text = "COMPLETED" if row['status'] == 'completed' else "PENDING"
            result += f"- **[{row['id']}]** {status_icon} {row['task']}\n   - Status: {status_text}\n   - Created: {row['created_at']}\n\n"
        return result
    except Exception as e:
        return f"❌ Error retrieving tasks: {str(e)}"

@tool
def complete_todo_tool(todo_id: str):
    """Marks an existing task as completed. Requires the ID of the task."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE todos SET status = 'completed' WHERE id = ?", (todo_id,))
        conn.commit()
        conn.close()
        return f"✅ Verified: Task ID {todo_id} marked as complete."
    except Exception as e:
        return f"❌ Error completing task: {str(e)}"

@tool
def delete_todo_tool(todo_id: str):
    """Deletes/Terminates a task from the database by its ID."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        conn.commit()
        conn.close()
        return f"✅ Confirmed: Task ID {todo_id} has been deleted."
    except Exception as e:
        return f"❌ Error deleting task: {str(e)}"

def complete_todo(todo_id: str):
    # Non-tool wrapper for UI button
    return complete_todo_tool.invoke({"todo_id": todo_id})

def delete_todo(todo_id: str):
    # Non-tool wrapper for UI button
    return delete_todo_tool.invoke({"todo_id": todo_id})

def list_todos():
    # Non-tool wrapper for UI list
    return list_todos_tool.invoke({})

def get_all_todos_df():
    try:
        import pandas as pd
        conn = get_db_connection()
        df = pd.read_sql_query("SELECT * FROM todos ORDER BY created_at DESC", conn)
        conn.close()
        return df
    except Exception as e:
        import pandas as pd
        return pd.DataFrame()

# Initialize DB on import
init_db()

class TodoAgent:
    def __init__(self, mode="groq"):
        self.llm = LLMService.get_llm(mode)
        self.tools = [add_todo_tool, list_todos_tool, complete_todo_tool, delete_todo_tool]
        # Modern direct tool binding (avoids broken agents package)
        try:
            self.model_with_tools = self.llm.bind_tools(self.tools)
        except Exception:
            # Fallback for very weird versions that don't even have bind_tools
            self.model_with_tools = self.llm

    def run(self, user_input: str):
        try:
            system_msg = "You are a specialized Task Management Agent (NOVA-TASKS). Your objective is to manage the user's todo list using the provided tools. If a tool call is needed, generate it. After any modification, summarize the queue status."
            msg = self.model_with_tools.invoke(user_input)
            
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                responses = []
                for tool_call in msg.tool_calls:
                    tool_name = tool_call["name"]
                    tool_args = tool_call["args"]
                    
                    # Find and execute the tool
                    matched = False
                    for tool in self.tools:
                        if tool.name == tool_name:
                            tool_res = tool.invoke(tool_args)
                            responses.append(tool_res)
                            matched = True
                            break
                    if not matched:
                        responses.append(f"Instruction '{tool_name}' not recognized in protocol.")
                
                return "\n".join(responses) + "\n\n" + list_todos()
            else:
                return msg.content
        except Exception as e:
            return f"Agent Analysis Failure: {str(e)}"

