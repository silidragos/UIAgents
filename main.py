from crewai import Crew, Process
from agents import HealthAppAgents
from tasks import HealthAppTasks

# 1. Initialize our Factories
agents = HealthAppAgents()
tasks = HealthAppTasks()

# 2. Define the inputs (from terminal)
print("Enter patient inputs:\n")
while True:
    patient_diagnosis = input("Patient diagnosis: ").strip()
    if patient_diagnosis:
        break
    print("Diagnosis cannot be empty. Please try again.\n")
patient_habits = input("Patient habits / lifestyle: ").strip()
print()

# 3. Instantiate Agents
bct_expert = agents.bct_agent()
motivator_coach = agents.motivator_agent()
ui_strategist = agents.ui_strategist_agent()
tester = agents.persona_tester_agent()
app_descriptor = agents.app_descriptor_agent()

# --- Phase 1: Sequential crew (Motivator → BCT → Persona), up to 3 revision rounds ---
MAX_REVISION_ROUNDS = 3
revision_feedback = None
agreed_result = None

for round_num in range(1, MAX_REVISION_ROUNDS + 1):
    if round_num > 1:
        print(f"\n--- Revision round {round_num}/{MAX_REVISION_ROUNDS} (patient requested changes) ---\n")

    task_motivator = tasks.psychological_mapping_task(
        motivator_coach, patient_diagnosis, patient_habits, revision_feedback=revision_feedback
    )
    task_bct = tasks.clinical_analysis_task(
        bct_expert, patient_diagnosis, patient_habits, revision_feedback=revision_feedback
    )
    task_persona = tasks.persona_mediator_task(tester, patient_diagnosis)

    task_bct.context = [task_motivator]
    task_persona.context = [task_motivator, task_bct]

    agreement_crew = Crew(
        agents=[motivator_coach, bct_expert, tester],
        tasks=[task_motivator, task_bct, task_persona],
        process=Process.sequential,
        verbose=True,
    )
    agreed_result = agreement_crew.kickoff()
    result_str = str(agreed_result).strip().upper()

    if "APPROVED" in result_str:
        print("\n--- Patient approved the plan ---\n")
        break
    if "REVISION_NEEDED" in result_str and round_num < MAX_REVISION_ROUNDS:
        revision_feedback = str(agreed_result)
        continue
    break

print("\n########################")
print("## AGREED CARE PLAN    ##")
print("########################\n")
print(agreed_result)

# --- Phase 2: UI composition + Persona validation, up to 3 revision rounds ---
agreed_plan = getattr(agreed_result, "raw", str(agreed_result))
ui_revision_feedback = None
result = None

for round_num in range(1, MAX_REVISION_ROUNDS + 1):
    if round_num > 1:
        print(f"\n--- Phase 2 revision round {round_num}/{MAX_REVISION_ROUNDS} (persona requested UI changes) ---\n")

    task_ui = tasks.ui_composition_task(
        ui_strategist, agreed_plan=agreed_plan, revision_feedback=ui_revision_feedback
    )
    task_validation = tasks.persona_validation_task(tester, patient_diagnosis)
    task_validation.context = [task_ui]

    ui_crew = Crew(
        agents=[ui_strategist, tester],
        tasks=[task_ui, task_validation],
        process=Process.sequential,
        verbose=True,
    )
    result = ui_crew.kickoff()
    result_str = str(result).strip().upper()

    if "APPROVED" in result_str:
        print("\n--- Persona approved the UI blueprint ---\n")
        break
    if "REVISION_NEEDED" in result_str and round_num < MAX_REVISION_ROUNDS:
        ui_revision_feedback = str(result)
        continue
    break

# --- Phase 3: Final one-page app description from agreed UI ---
agreed_ui_blueprint = getattr(result, "raw", str(result))
task_final_desc = tasks.one_page_app_description_task(app_descriptor, agreed_ui_blueprint=agreed_ui_blueprint)
descriptor_crew = Crew(
    agents=[app_descriptor],
    tasks=[task_final_desc],
    process=Process.sequential,
    verbose=True,
)
final_result = descriptor_crew.kickoff()

print("\n\n########################")
print("## FINAL APP BLUEPRINT ##")
print("########################\n")
print(final_result)

# --- Debug shortlist: selected BCTs, motivators, UI components ---
task_shortlist = tasks.selection_shortlist_task(
    app_descriptor,
    agreed_plan=agreed_plan,
    agreed_ui_blueprint=agreed_ui_blueprint,
)
shortlist_crew = Crew(
    agents=[app_descriptor],
    tasks=[task_shortlist],
    process=Process.sequential,
    verbose=False,
)
shortlist_result = shortlist_crew.kickoff()

print("\n\n########################")
print("## SELECTED MOTIVATORS, BCTs & UI COMPONENTS (debug) ##")
print("########################\n")
print(shortlist_result)
