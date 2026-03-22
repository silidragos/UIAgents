import os
from crewai import Agent, LLM

# Connect to LM Studio
llm = LLM(
    model="openai/qwen3.5-0.8b", # or your specific Qwen version
    base_url="http://localhost:1234/v1",
    api_key="lm-studio",
)

def load_prompt(filename):
    path = os.path.join('agents', filename)
    with open(path, 'r') as f:
        return f.read()

# Define Agents
class HealthAppAgents:
    def bct_agent(self):
        return Agent(
            role="BCT Specialist",
            goal="Derive clinical BCTs from the Motivator's process motivators and patient context",
            backstory=load_prompt('bct_expert.md'),
            llm=llm,
            verbose=True,
            allow_delegation=False
        )

    def motivator_agent(self):
        return Agent(
            role="Psychological Motivator",
            goal="Propose process motivators for the patient's diagnosis and habits before BCTs are chosen",
            backstory=load_prompt('process_motivator.md'),
            llm=llm,
            verbose=True,
            allow_delegation=False
        )

    def ui_strategist_agent(self):
        return Agent(
            role="UI Strategist",
            goal="Map strategies to UI components",
            backstory=load_prompt('ui_strategist.md'),
            llm=llm,
            verbose=True,
            allow_delegation=True # Can ask others for clarification
        )

    def persona_tester_agent(self):
        return Agent(
            role="Patient Persona Tester",
            goal="Critique the final app design from a patient's perspective",
            backstory=load_prompt('persona_tester.md'),
            llm=llm,
            verbose=True
        )

    def app_descriptor_agent(self):
        return Agent(
            role="One-Page App Descriptor",
            goal="Describe thoroughly how the one-page website/app should look and behave from the agreed UI blueprint",
            backstory=load_prompt('app_descriptor.md'),
            llm=llm,
            verbose=True,
            allow_delegation=False
        )