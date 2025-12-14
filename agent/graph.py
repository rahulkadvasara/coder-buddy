from dotenv import load_dotenv
from langchain_core.globals import set_verbose, set_debug
from langchain_groq.chat_models import ChatGroq
from langgraph.constants import END
from langgraph.graph import StateGraph
from langgraph.prebuilt import create_react_agent

from agent.prompts import *
from agent.states import *
from agent.tools import (
    write_file, read_file, open_file, get_current_directory, list_files,
    repo_browser_open_file, repo_browser_list_files, repo_browser_write_file
)

_ = load_dotenv()

set_debug(False)
set_verbose(False)

llm = ChatGroq(model="llama-3.3-70b-versatile")


def planner_agent(state: dict) -> dict:
    """Converts user prompt into a structured Plan."""
    import logging
    import json
    logger = logging.getLogger(__name__)
    
    logger.info("🎯 Planner agent starting...")
    user_prompt = state["user_prompt"]
    logger.info(f"Processing prompt: {user_prompt[:100]}...")
    
    # Use regular invoke and parse JSON manually
    response = llm.invoke(planner_prompt(user_prompt))
    
    try:
        # Try to extract JSON from the response
        content = response.content.strip()
        
        # Look for JSON in the response
        if "```json" in content:
            json_start = content.find("```json") + 7
            json_end = content.find("```", json_start)
            json_str = content[json_start:json_end].strip()
        elif content.startswith("{") and content.endswith("}"):
            json_str = content
        else:
            # If no clear JSON, try to find it
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                json_str = json_match.group()
            else:
                raise ValueError("No JSON found in response")
        
        # Parse the JSON
        plan_data = json.loads(json_str)
        resp = Plan(**plan_data)
        
    except Exception as e:
        logger.error(f"Failed to parse planner response: {e}")
        logger.error(f"Response content: {response.content}")
        raise ValueError(f"Planner response parsing failed: {e}")
    
    logger.info(f"✅ Plan created: {resp.name}")
    return {"plan": resp}


def architect_agent(state: dict) -> dict:
    """Creates TaskPlan from Plan."""
    import logging
    import json
    logger = logging.getLogger(__name__)
    
    logger.info("🏗️ Architect agent starting...")
    plan: Plan = state["plan"]
    logger.info(f"Creating task plan for: {plan.name}")
    
    # Use regular invoke and parse JSON manually
    response = llm.invoke(architect_prompt(plan=plan.model_dump_json()))
    
    try:
        # Try to extract JSON from the response
        content = response.content.strip()
        
        # Look for JSON in the response
        if "```json" in content:
            json_start = content.find("```json") + 7
            json_end = content.find("```", json_start)
            json_str = content[json_start:json_end].strip()
        elif content.startswith("{") and content.endswith("}"):
            json_str = content
        else:
            # If no clear JSON, try to find it
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                json_str = json_match.group()
            else:
                raise ValueError("No JSON found in response")
        
        # Parse the JSON
        task_data = json.loads(json_str)
        resp = TaskPlan(**task_data)
        
    except Exception as e:
        logger.error(f"Failed to parse architect response: {e}")
        logger.error(f"Response content: {response.content}")
        raise ValueError(f"Architect response parsing failed: {e}")

    resp.plan = plan
    logger.info(f"✅ Task plan created with {len(resp.implementation_steps)} steps")
    return {"task_plan": resp}


def coder_agent(state: dict) -> dict:
    """LangGraph tool-using coder agent."""
    import logging
    logger = logging.getLogger(__name__)
    
    coder_state: CoderState = state.get("coder_state")
    if coder_state is None:
        coder_state = CoderState(task_plan=state["task_plan"], current_step_idx=0)

    steps = coder_state.task_plan.implementation_steps
    if coder_state.current_step_idx >= len(steps):
        logger.info("🎉 All coding tasks completed!")
        return {"coder_state": coder_state, "status": "DONE"}

    current_task = steps[coder_state.current_step_idx]
    logger.info(f"💻 Coder agent working on step {coder_state.current_step_idx + 1}/{len(steps)}: {current_task.filepath}")
    
    existing_content = read_file.run(current_task.filepath)

    system_prompt = coder_system_prompt()
    # Get project context by reading existing files
    project_files = []
    try:
        files_list = list_files.run(".")
        if files_list and files_list != "No files found.":
            for file_path in files_list.split('\n'):
                if file_path.strip() and file_path != current_task.filepath:
                    file_content = read_file.run(file_path.strip())
                    if file_content:
                        project_files.append(f"=== {file_path} ===\n{file_content}\n")
    except:
        pass
    
    project_context = "\n".join(project_files) if project_files else "No existing files."
    
    user_prompt = (
        f"🎯 IMPLEMENTATION TASK:\n"
        f"File to implement: {current_task.filepath}\n"
        f"Task description: {current_task.task_description}\n\n"
        f"📁 EXISTING PROJECT FILES:\n{project_context}\n\n"
        f"📋 CURRENT FILE CONTENT:\n{existing_content if existing_content else 'File does not exist yet.'}\n\n"
        f"🔧 IMPLEMENTATION REQUIREMENTS:\n"
        f"1. Create a COMPLETE, production-ready file with proper formatting and indentation\n"
        f"2. Include comprehensive comments and documentation\n"
        f"3. Implement ALL functionality described in the task description\n"
        f"4. Ensure integration with existing project files\n"
        f"5. Follow modern web development best practices\n"
        f"6. Add proper error handling and validation\n"
        f"7. Include accessibility features (ARIA labels, keyboard navigation)\n"
        f"8. Create responsive design that works on all devices\n"
        f"9. Use semantic HTML5, modern CSS, and ES6+ JavaScript\n"
        f"10. Add loading states, animations, and user feedback\n\n"
        f"🛠️ AVAILABLE TOOLS:\n"
        f"- read_file(path) or repo_browser.open_file(path): Read existing files\n"
        f"- write_file(path, content) or repo_browser.write_file(path, content): Save your implementation\n"
        f"- list_files(directory): List project files\n\n"
        f"⚡ ACTION REQUIRED:\n"
        f"Use write_file('{current_task.filepath}', content) to save your complete implementation.\n"
        f"Make sure the file is production-ready with proper formatting, comprehensive functionality, and modern best practices.\n"
        f"CRITICAL: Use ONLY single-line comments (//) in JavaScript code. NEVER use /* */ block comments."
    )

    coder_tools = [
        read_file, open_file, write_file, list_files, get_current_directory,
        repo_browser_open_file, repo_browser_list_files, repo_browser_write_file
    ]
    react_agent = create_react_agent(llm, coder_tools)

    try:
        logger.info(f"Executing coder task: {current_task.task_description[:100]}...")
        react_agent.invoke({"messages": [{"role": "system", "content": system_prompt},
                                         {"role": "user", "content": user_prompt}]})
        logger.info(f"✅ Completed task for {current_task.filepath}")
    except Exception as e:
        logger.error(f"❌ Error in coder task: {e}")
        raise

    coder_state.current_step_idx += 1
    return {"coder_state": coder_state}


graph = StateGraph(dict)

graph.add_node("planner", planner_agent)
graph.add_node("architect", architect_agent)
graph.add_node("coder", coder_agent)

graph.add_edge("planner", "architect")
graph.add_edge("architect", "coder")
graph.add_conditional_edges(
    "coder",
    lambda s: "END" if s.get("status") == "DONE" else "coder",
    {"END": END, "coder": "coder"}
)

graph.set_entry_point("planner")
agent = graph.compile()
if __name__ == "__main__":
    result = agent.invoke({"user_prompt": "Build a colourful modern todo app in html css and js"},
                          {"recursion_limit": 100})
    print("Final State:", result)
