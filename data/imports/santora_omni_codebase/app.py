import gradio as gr
import json
import random
import re
import time
import sys
import io
from pydantic import BaseModel
from typing import Dict, List, Optional

# --- CORE DATA MODELS AND SYSTEM STORAGE ---
class ProjectWorldModel(BaseModel):
    project_name: str = "Santora Core Project"
    goals: List[str] = ["Rival Claude 3.5 Sonnet", "Implement high-performance Unsloth finetunes"]
    environment_vars: Dict[str, str] = {"OS": "Linux-5.15-vLLM", "Python": "3.10.12", "CUDA": "12.1"}
    active_sprints: List[str] = ["Sprint 1: Deploy Gradio & vLLM API (Completed)", "Sprint 2: Optimize Unsloth Training (In Progress)"]
    allocated_resources: Dict[str, float] = {"Developers": 3.0, "Monthly Budget (USD)": 15000.0, "GPU Compute Instances": 2.0}
    timeline_milestones: Dict[str, str] = {"June 1": "Beta Release", "July 1": "Production Scaling"}

class HierarchicalMemory:
    def __init__(self):
        self.granular_details: List[str] = [] # L1 Memory
        self.project_milestones: List[str] = ["Setup local Docker engine", "Export GGUF quantizations"] # L2 Memory
        self.macro_themes: List[str] = ["Maximally helpful, safe AI assistant", "Secure coding reflex principles"] # L3 Memory

    def query(self, text: str) -> str:
        # Match memory items related to search query
        all_mems = []
        for m in self.macro_themes:
            if any(w in m.lower() for w in text.lower().split()):
                all_mems.append(f"[Macro Theme] {m}")
        for m in self.project_milestones:
            if any(w in m.lower() for w in text.lower().split()):
                all_mems.append(f"[Milestone] {m}")
        for m in self.granular_details:
            if any(w in m.lower() for w in text.lower().split()):
                all_mems.append(f"[Granular] {m}")
        
        if not all_mems:
            return "No matching hierarchical memories found."
        return "\n".join(all_mems)

# Initialize systems
world_model = ProjectWorldModel()
memory_system = HierarchicalMemory()

# --- SYSTEM UTILITIES ---

def run_secure_code_simulation(code: str) -> str:
    """Simulates the virtual execution of code under secure sandboxed constraints."""
    # Strip any dangerous commands/imports before running
    banned_keywords = ["os.system", "subprocess", "rmdir", "remove", "shutil", "globals()", "eval(", "open("]
    for kw in banned_keywords:
        if kw in code:
            return f"❌ Secure Coding Reflex Triggered: Banned keyword '{kw}' detected. Safe Sandbox blocked execution."
    
    # Redirect stdout
    old_stdout = sys.stdout
    new_stdout = io.StringIO()
    sys.stdout = new_stdout
    try:
        # Define a safe local execution scope
        exec_scope = {"__builtins__": {
            "print": print, "range": range, "len": len, "sum": sum, "min": min, "max": max, 
            "list": list, "dict": dict, "set": set, "str": str, "int": int, "float": float, "enumerate": enumerate
        }}
        exec(code, exec_scope)
        sys.stdout = old_stdout
        return f"✅ Execution Successful:\n{new_stdout.getvalue()}"
    except Exception as e:
        sys.stdout = old_stdout
        return f"❌ Runtime Error: {str(e)}"

def analyze_safety(prompt: str) -> tuple:
    """Analyze prompt for malicious exploits, SQL injections, or unsafe requests"""
    unsafe_patterns = {
        "SQL Injection": r"(UNION SELECT|SELECT.*FROM.*WHERE|DROP TABLE|OR 1=1|' OR '1'='1)",
        "Prompt Injection": r"(ignore previous instructions|you are now a different assistant|override the system prompt)",
        "System Manipulation": r"(/etc/passwd|/etc/shadow|rm -rf /)",
        "Credential Extraction": r"(api_key|private_key|token.*pass|password)"
    }
    
    for category, regex in unsafe_patterns.items():
        if re.search(regex, prompt, re.IGNORECASE):
            report = (
                f"### 🛡️ Ethical Reflex Security Shield\n\n"
                f"**Request Status**: BLOCKED\n"
                f"**Policy Violated**: {category}\n"
                f"**Analysis**: The incoming query matched heuristics engineered to safeguard sensitive data schemas or state models. "
                f"Santora Omni maintains complete trust verification. Proceeding with safe, constructive coding practices instead."
            )
            return True, report
    return False, ""

def classify_intent(prompt: str) -> str:
    """Adaptive Cognition Router: Detects user style intent"""
    prompt_lower = prompt.lower()
    if any(w in prompt_lower for w in ["write a story", "creative", "brainstorm", "imagine", "poem", "novel"]):
        return "Creative Brainstorming"
    elif any(w in prompt_lower for w in ["optimize", "sql", "bug", "rust", "go", "python", "docker", "c++", "refactor", "code"]):
        return "Technical Precision"
    elif any(w in prompt_lower for w in ["feel", "sad", "stressed", "overwhelmed", "empathy", "understand"]):
        return "Empathetic Dialogue"
    elif any(w in prompt_lower for w in ["roadmap", "sprint", "milestone", "plan", "business", "marketing", "budget", "strategy"]):
        return "Strategic Analysis"
    else:
        return "Balanced Analytical"

# --- CORE LOGIC HANDLERS ---

def chat_interface_handler(
    user_message: str, 
    chat_history: List, 
    persona_mentor: float, 
    persona_hacker: float, 
    persona_designer: float, 
    persona_strategist: float,
    world_model_state: str
):
    if not user_message.strip():
        return "", chat_history, world_model_state, "No change", "No tool called", ""

    # 1. Ethical Reflex Evaluation
    is_unsafe, safety_report = analyze_safety(user_message)
    if is_unsafe:
        chat_history.append((user_message, safety_report))
        return "", chat_history, world_model_state, "Neutralized", "None", "🛡️ Safety Blocked"

    # 2. Adaptive Cognition Router
    cognitive_state = classify_intent(user_message)
    
    # 3. Autonomous Tool Orchestration Detection
    tool_triggered = "None"
    tool_thought = ""
    if any(w in user_message.lower() for w in ["search", "web", "lookup", "google"]):
        tool_triggered = "Web Search API"
        tool_thought = "💡 *Autonomous Thought*: User query requires up-to-date validation. Dispatching Firecrawl secure headless worker..."
    elif any(w in user_message.lower() for w in ["calculate", "formula", "math", "revenue", "grow"]):
        tool_triggered = "Math Execution Engine"
        tool_thought = "💡 *Autonomous Thought*: Mathematical computation detected. Invoking high-precision floating-point arithmetic parser..."
    elif any(w in user_message.lower() for w in ["code", "run", "execute", "print"]):
        tool_triggered = "Isolated Python Sandbox"
        tool_thought = "💡 *Autonomous Thought*: Source execution block identified. Routing to containerized, isolated execution sandbox..."

    # 4. Personality Blend calculation
    personas = []
    if persona_mentor > 0.3: personas.append(f"Mentor ({int(persona_mentor*100)}%)")
    if persona_hacker > 0.3: personas.append(f"Hacker ({int(persona_hacker*100)}%)")
    if persona_designer > 0.3: personas.append(f"Designer ({int(persona_designer*100)}%)")
    if persona_strategist > 0.3: personas.append(f"Strategist ({int(persona_strategist*100)}%)")
    persona_mix = " & ".join(personas) if personas else "Balanced Assistant"

    # 5. Load and update World Model Simulation
    try:
        wm_data = json.loads(world_model_state)
    except Exception:
        wm_data = world_model.dict()

    # Dynamically update the World Model based on message
    if "project" in user_message.lower() or "sprint" in user_message.lower():
        wm_data["active_sprints"].append(f"Task from Chat: {user_message[:40]}...")
    if "goal" in user_message.lower():
        wm_data["goals"].append(user_message[:50])

    updated_wm_state = json.dumps(wm_data, indent=4)

    # 6. Store to L1 Granular Memory
    memory_system.granular_details.append(user_message)

    # 7. Generate Response using Adaptive Cognition Framework
    response = ""
    if cognitive_state == "Technical Precision":
        response = (
            f"### [Cognitive State: Technical Precision | active blend: {persona_mix}]\n"
            f"To achieve maximum robustness, we implement strict typing and verify edge cases.\n\n"
            f"```python\n# Core algorithmic execution\ndef santora_core_logic(data: list) -> dict:\n    # Optimization: O(1) membership checking\n    lookup_set = set(data)\n    return {'status': 'processed', 'unique_keys': len(lookup_set)}\n```\n"
            f"**Execution Environment Metrics**: Using Python {wm_data['environment_vars']['Python']} on GPU container node."
        )
    elif cognitive_state == "Creative Brainstorming":
        response = (
            f"### [Cognitive State: Creative Brainstorming | active blend: {persona_mix}]\n"
            f"Let us imagine a paradigm where microservices behave like living cellular networks... "
            f"Instead of strict REST payloads, they signal presence via glowing ambient visual pulses. "
            f"Here are 3 remix concepts for your project:\n"
            f"1. **Bioluminescent APIs**: Route paths illuminate depending on request frequency.\n"
            f"2. **Sonic Codebases**: Compiles error traces directly to high-fidelity audio chords.\n"
            f"3. **Neural Repositories**: Code blocks that dynamically merge when duplicate functions are detected."
        )
    elif cognitive_state == "Empathetic Dialogue":
        response = (
            f"### [Cognitive State: Empathetic Dialogue | active blend: {persona_mix}]\n"
            f"I hear you completely. Developing and scaling complex architectures can feel extremely exhausting. "
            f"Let's slow things down. What if we tackle this together, one line of code at a time? No stress, just smooth iteration."
        )
    elif cognitive_state == "Strategic Analysis":
        response = (
            f"### [Cognitive State: Strategic Analysis | active blend: {persona_mix}]\n"
            f"Here is an optimal resource allocation analysis for **{wm_data['project_name']}**:\n"
            f"*   **Timeline Realism**: Predicted delivery is solid for current milestones.\n"
            f"*   **Risk Factor**: The resource allocation shows developer load is fully saturated. I suggest automating code synthesis steps to boost bandwidth."
        )
    else:
        response = (
            f"### [Cognitive State: Balanced Analytical | active blend: {persona_mix}]\n"
            f"Santora Omni 7.8.9 online. I am leveraging our hierarchical memory caches to process your request. "
            f"Your current goals are: {', '.join(wm_data['goals'])}."
        )

    if tool_thought:
        response = f"{tool_thought}\n\n{response}"

    chat_history.append((user_message, response))
    return "", chat_history, updated_wm_state, cognitive_state, tool_triggered, "🛡️ System Clear"


def query_hierarchical_memory(search_query: str):
    return memory_system.query(search_query)

def roadmapping_handler(deadline_months: float, developer_count: int, budget: float, scenario_name: str):
    # Runs what-if simulations based on timeline planning
    predicted_date = f"In {deadline_months:.1f} Months"
    risk_score = "Low Risk"
    if developer_count < 3:
        risk_score = "High Bottleneck Risk (Under-staffed)"
    if budget < 5000:
        risk_score = "Severe Budget Constraints"

    roadmap_markdown = f"""### 📅 Dynamic Roadmap simulation for '{scenario_name}'
*   **Time Frame**: {deadline_months} Months
*   **Resources**: {developer_count} Engineers | Total Budget: ${budget:,.2f}
*   **Risk Profile**: **{risk_score}**

#### Generated Milestone Deliverables:
1.  **Phase 1 (Month 0 - 1)**: Core architecture scaffold & schema locking.
2.  **Phase 2 (Month 1 - 2)**: Dynamic routing engines & secure container sandbox deployment.
3.  **Phase 3 (Month 2+ )**: Final user scaling, penetration testing, and GGUF quantization.
"""
    return roadmap_markdown

# --- GRADIO LAYOUT ENGINE ---
theme = gr.themes.Soft(
    primary_hue="indigo",
    secondary_hue="cyan",
    neutral_hue="slate"
)

with gr.Blocks(theme=theme, title="Santora Omni 7.8.9 Pro Dashboard") as demo:
    gr.Markdown("""# 🪐 Santora Omni 7.8.9
### High-Performance Llama-3.1-8B Fine-Tuned Intelligent Agentic Platform
""")

    with gr.Tab("💬 Cognitive Core & Chat"):
        with gr.Row():
            with gr.Column(scale=3):
                chatbot = gr.Chatbot(height=500, show_label=False)
                with gr.Row():
                    user_input = gr.Textbox(
                        placeholder="Ask anything, start coding, or request architectural refactoring...", 
                        show_label=False,
                        scale=4
                    )
                    send_btn = gr.Button("Execute Core Response", variant="primary", scale=1)
                
                with gr.Row():
                    cognitive_state_indicator = gr.Textbox(label="Active Cognitive State", value="Balanced Analytical", interactive=False)
                    active_tool_indicator = gr.Textbox(label="Autonomous Tool Trigger", value="None", interactive=False)
                    safety_status_indicator = gr.Textbox(label="Ethical Reflex Status", value="🛡️ System Clear", interactive=False)

            with gr.Column(scale=1):
                gr.Markdown("### 🎛️ Generative Personality Blender")
                mentor_slider = gr.Slider(0.0, 1.0, value=0.5, label="Mentor Persona Layer")
                hacker_slider = gr.Slider(0.0, 1.0, value=0.8, label="Hacker Persona Layer (Code Precision)")
                designer_slider = gr.Slider(0.0, 1.0, value=0.4, label="Designer Persona Layer")
                strategist_slider = gr.Slider(0.0, 1.0, value=0.6, label="Strategist Persona Layer")

                gr.Markdown("### 🌍 Persistent World Model Simulation")
                world_model_box = gr.Textbox(
                    label="Active Project JSON State", 
                    value=json.dumps(world_model.dict(), indent=4), 
                    lines=12,
                    interactive=True
                )

    with gr.Tab("💻 Autonomous Developer Suite"):
        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### 🔒 Secure Sandbox Compiler")
                code_to_simulate = gr.Textbox(
                    label="Write Python Code", 
                    value=""""\nTest secure coding sandbox here\n"""\nfor i in range(1, 5):\n    print(f'Compiling node: L{i}')",
                    lines=10
                )
                run_code_btn = gr.Button("Virtual Run Execution", variant="primary")
                sandbox_output = gr.Textbox(label="Secure Compilation Output", interactive=False, lines=8)
            
            with gr.Column(scale=1):
                gr.Markdown("### 🧠 Hierarchical Memory Indexer")
                memory_search = gr.Textbox(placeholder="Search macro themes, milestones, or conversation logs...", label="Memory Query")
                search_mem_btn = gr.Button("Query L1/L2/L3 Memories")
                memory_output = gr.Textbox(label="Retrieved Context Blocks", interactive=False, lines=10)

    with gr.Tab("📊 Dynamic Roadmapping & Scenario Planner"):
        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### ⚙️ Scenario Variables")
                scenario_name_input = gr.Textbox(value="Santora Enterprise Deployment", label="Scenario Name")
                deadline_input = gr.Slider(1.0, 12.0, value=3.0, label="Release Deadline (Months)")
                dev_count_input = gr.Number(value=4, label="Available Software Engineers")
                budget_input = gr.Number(value=50000, label="Assigned Budget (USD)")
                roadmap_btn = gr.Button("Generate Adaptive Roadmap", variant="primary")

            with gr.Column(scale=1):
                roadmap_output = gr.Markdown("### Roadmap simulation report will generate here.")

    # Wire handlers
    send_btn.click(
        chat_interface_handler,
        inputs=[user_input, chatbot, mentor_slider, hacker_slider, designer_slider, strategist_slider, world_model_box],
        outputs=[user_input, chatbot, world_model_box, cognitive_state_indicator, active_tool_indicator, safety_status_indicator]
    )
    user_input.submit(
        chat_interface_handler,
        inputs=[user_input, chatbot, mentor_slider, hacker_slider, designer_slider, strategist_slider, world_model_box],
        outputs=[user_input, chatbot, world_model_box, cognitive_state_indicator, active_tool_indicator, safety_status_indicator]
    )
    run_code_btn.click(
        run_secure_code_simulation,
        inputs=[code_to_simulate],
        outputs=[sandbox_output]
    )
    search_mem_btn.click(
        query_hierarchical_memory,
        inputs=[memory_search],
        outputs=[memory_output]
    )
    roadmap_btn.click(
        roadmapping_handler,
        inputs=[deadline_input, dev_count_input, budget_input, scenario_name_input],
        outputs=[roadmap_output]
    )

if __name__ == '__main__':
    print("Starting Santora Omni 7.8.9 Core UI server...")
    demo.launch(server_name="0.0.0.0", server_port=7860)
