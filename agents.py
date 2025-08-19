# agents.py
import re
import os
import subprocess
from dataclasses import dataclass, field
from typing import List, Tuple
from rag_system import CPAssistant
from langchain.llms.base import BaseLLM

# --- Data structures for storing problem information ---
@dataclass
class Subtask:
    id: int
    constraints: str
    difficulty: str

@dataclass
class Problem:
    title: str
    statement: str
    samples: List[Tuple[str, str]]
    subtasks: List[Subtask] = field(default_factory=list)

# --- Agent Definitions ---

class AnalysisAgent:
    """Agent specializing in parsing raw problem text."""
    def analyze(self, text: str) -> Problem:
        print("🕵️  Analysis Agent: Starting problem analysis...")
        title = self._extract(text, r'Problem\s+[A-Z]?\s*[:.]?\s*(.+?)(?:\n|\r)', "Unknown Problem")
        samples = self._extract_samples(text)
        subtasks_text = re.findall(r'Subtask\s+(\d+)\s*.*?:\s*(.*?)(?=Subtask|\Z)', text, re.DOTALL | re.IGNORECASE)
        
        subtasks = []
        if subtasks_text:
            for i, (sub_id, const) in enumerate(subtasks_text):
                subtasks.append(Subtask(id=int(sub_id), constraints=const.strip(), difficulty=self._classify(const)))
        else: # If no explicit subtasks, assume one main task
            subtasks.append(Subtask(id=1, constraints="Full constraints", difficulty="medium"))
            
        print(f"✅ Analysis Agent: Analysis complete. Found {len(subtasks)} subtask(s).")
        return Problem(title=title, statement=text, samples=samples, subtasks=subtasks)

    def _extract(self, text, pattern, default=""): return match.group(1).strip() if (match := re.search(pattern, text, re.IGNORECASE)) else default
    def _extract_samples(self, text): return [(m.group(1).strip(), m.group(2).strip()) for m in re.finditer(r'Sample Input.*?\n(.*?)\nSample Output.*?\n(.*?)(?=\n\n|\Z)', text, re.DOTALL)]
    def _classify(self, const):
        nums = [int(n) for n in re.findall(r'(\d+)', const)]; max_n = max(nums) if nums else 0
        if max_n <= 1000: return "easy"
        if max_n <= 200000: return "medium"
        return "hard"

class StrategyAgent:
    """Agent specializing in finding solution strategies by querying the RAG system."""
    def __init__(self, rag_system: CPAssistant):
        self.rag = rag_system

    def get_strategy(self, problem: Problem, subtask: Subtask) -> str:
        """Finds a strategy by describing the problem in detail to the RAG."""
        print(f"🤔 Strategy Agent: Finding strategy for Subtask {subtask.id} ({subtask.difficulty})...")
        query = f"""
        Given a competitive programming problem with constraints '{subtask.constraints}', what is the best C++ algorithm? 
        Problem description: {problem.statement[:500]}...
        """
        response = self.rag.ask(query)
        strategy = response.get("result", "Default to brute force or a simple simulation.")
        print(f"✅ Strategy Agent: Strategy found.")
        return strategy

class CodingAgent:
    """Agent specializing in writing C++ code based on a given strategy, optimized for small models."""
    def __init__(self, llm: BaseLLM):
        self.llm = llm
        try:
            with open('data/templates/cpp_template.cpp', 'r', encoding='utf-8') as f:
                self.template = f.read()
        except FileNotFoundError:
            print("❌ Error: Template file 'data/templates/cpp_template.cpp' not found.")
            self.template = "// Template not found"

    def generate(self, strategy: str, problem: Problem) -> str:
        """Generates C++ code and safely inserts it into the template."""
        print("💻 Coding Agent (tinydolphin): Starting C++ code generation...")
        prompt = f"""
[INST] You are an expert C++ competitive programmer.
Your task is to implement the logic for the `solve()` function based on the problem statement and the given strategy.

**PROBLEM STATEMENT:**
{problem.statement}

**STRATEGY & CONTEXT:**
{strategy}

**INSTRUCTIONS:**
- ONLY provide the C++ code for the BODY of the `solve()` function.
- Do not include the function signature `void solve() {{ ... }}`.
- Your code must be complete, correct, and directly solve the problem.
- Do not output any explanation, just the code.
[/INST]
"""
        solution_body = self.llm.invoke(prompt)
        
        # Safely extract the code and replace the TODO in the template
        solution_code_cleaned = self._extract_cpp_code(solution_body)
        final_code = self.template.replace("// TODO: AI will implement the solution logic here", solution_code_cleaned)
        
        print("✅ Coding Agent (tinydolphin): Code generation complete.")
        return final_code

    def _extract_cpp_code(self, text: str) -> str:
        # Try to find code within a ```cpp ... ``` block
        match = re.search(r'```(?:cpp)?\n(.*?)```', text, re.DOTALL)
        if match:
            return match.group(1).strip()
        # Fallback: remove instructions and return the rest
        text_no_inst = text.split('[/INST]')[-1]
        return text_no_inst.strip()

class ValidationAgent:
    """Agent specializing in compiling and testing code against sample cases."""
    def validate(self, code: str, samples: List[Tuple[str, str]]) -> bool:
        print("🧪 Validation Agent: Starting validation...")
        if not samples:
            print("⚠️  Validation Agent: No samples to validate against.")
            return True
        
        try:
            with open("temp_solution.cpp", "w", encoding='utf-8') as f: f.write(code)
            
            # Compile C++ code
            compile_result = subprocess.run(["g++", "temp_solution.cpp", "-o", "temp_solution", "-std=c++17", "-O2"], capture_output=True, text=True)
            if compile_result.returncode != 0:
                print(f"❌ Validation Agent: Compilation error!\n{compile_result.stderr}")
                return False
            
            # Run against each sample case
            for i, (inp, outp) in enumerate(samples):
                run_result = subprocess.run(["./temp_solution"], input=inp, capture_output=True, text=True, timeout=3)
                if run_result.returncode != 0:
                    print(f"❌ Validation Agent: Runtime error on sample {i+1}!\n{run_result.stderr}")
                    return False
                if run_result.stdout.strip() != outp.strip():
                    print(f"❌ Validation Agent: Wrong answer on sample {i+1}!")
                    print(f"   - Expected: '{outp.strip()}'")
                    print(f"   - Got:      '{run_result.stdout.strip()}'")
                    return False
            
            print("✅ Validation Agent: All samples passed!")
            return True
        finally:
            # Clean up temporary files
            for f in ["temp_solution.cpp", "temp_solution", "temp_solution.exe"]: # .exe for Windows
                if os.path.exists(f): os.remove(f)