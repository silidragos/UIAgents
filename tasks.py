from crewai import Task

class HealthAppTasks:
    def clinical_analysis_task(self, agent, diagnosis, habits, revision_feedback=None):
        desc = f"""
            You have the Process Motivator's proposal from the previous step (process motivators for this patient).
            Patient context (use together with that proposal):
            - Diagnosis: {diagnosis}
            - Prescribed Habits: {habits}

            Derive the most effective Behavior Change Techniques (BCTs) from your allowed list so they
            operationalize those process motivators and fit this clinical context.
            Explain WHY each BCT fits both the motivators and the medical situation.
            """
        if revision_feedback:
            desc += f"""

            [REVISION ROUND] The patient requested changes. Use this feedback to improve your proposal:
            {revision_feedback}
            """
        return Task(
            description=desc.strip(),
            expected_output="A structured list of 2-3 BCTs with clinical justification tied to the proposed process motivators.",
            agent=agent
        )

    def psychological_mapping_task(self, agent, diagnosis, habits, revision_feedback=None):
        desc = f"""
            This is the first clinical-design step (before BCTs are chosen).
            Patient context:
            - Diagnosis: {diagnosis}
            - Prescribed Habits: {habits}

            Propose 2-3 Process Motivators from your allowed list that would make this care plan feel
            engaging, rewarding, or natural for this patient. Do NOT assign BCTs—the BCT Specialist
            will derive BCTs from your motivators in the next step.
            """
        if revision_feedback:
            desc += f"""

            [REVISION ROUND] The patient requested changes. Use this feedback to improve your process motivator proposal:
            {revision_feedback}
            """
        return Task(
            description=desc.strip(),
            expected_output="A short list of 2-3 proposed Process Motivators with brief rationale (no BCTs yet).",
            agent=agent
        )

    def persona_mediator_task(self, agent, diagnosis):
        return Task(
            description=f"""
            You are mediating as the patient voice (someone with {diagnosis}).
            You have been given: (1) the Motivator's proposed process motivators for you, and
            (2) the BCT specialist's BCTs derived from those motivators for your situation.
            Your job: Decide if this combined plan serves the patient well.
            - If it is clinically sound AND engaging, output APPROVED and then provide the final agreed plan in this format:
              Agreed BCT list: [list the BCTs]
              BCT→Motivator mapping: [each BCT with its process motivator]
              Why this plan works for me: [brief patient-endorsed rationale]
            - If something is off (too clinical, too vague, or misaligned), output REVISION_NEEDED
              and clear, brief feedback for the BCT specialist and/or the Motivator so they can revise.
            """,
            expected_output="Either APPROVED followed by the three-section agreed plan, or REVISION_NEEDED with specific feedback for BCT and/or Motivator.",
            agent=agent
        )

    def agreement_task(self, diagnosis, habits):
        """Single task for the hierarchical crew: manager (Persona Tester) delegates to BCT and Motivator until satisfied. Do not set agent= so the manager gets delegation options to both crew agents."""
        return Task(
            description=f"""
            You are the patient (someone with {diagnosis}) and the decision-maker for your care plan.
            Patient context: Diagnosis = {diagnosis}. Prescribed habits: {habits}.

            Your goal: Obtain an agreed BCT list and BCT→Process Motivator mapping that works for you.
            You have two experts: the BCT Specialist and the Psychological Motivator. You MUST use BOTH.

            MANDATORY DELEGATION ORDER (do not skip steps):
            1. First, you MUST delegate to the Psychological Motivator. Ask them to propose process motivators for this patient's diagnosis and habits (from their official list). Do not proceed until you have this proposal.
            2. Then, you MUST delegate to the BCT Specialist with that motivator proposal. Ask them to derive behavior change techniques that operationalize those motivators for this patient. The BCT Specialist must use their official BCT list—do not accept BCTs from the Motivator alone.
            3. Only after you have received and reviewed BOTH outputs may you consider the plan. If you are not satisfied (too clinical, vague, or misaligned), delegate again to one or both with clear feedback until the plan feels right.
            4. When satisfied, produce your final output in EXACTLY this format (fill in the three sections):

            Agreed BCT list: [list the BCTs]
            BCT→Motivator mapping: [each BCT with its assigned process motivator]
            Why this plan works for me: [brief patient-endorsed rationale]
            """,
            expected_output="Exactly three sections: 'Agreed BCT list: …' ; 'BCT→Motivator mapping: …' ; 'Why this plan works for me: …'. You must have delegated to the Psychological Motivator first, then the BCT Specialist, before producing this.",
        )

    def ui_composition_task(self, agent, agreed_plan=None, revision_feedback=None):
        base = """
            Translate the BCT and Motivator pairs into a high-level UI Architecture.
            Decide which pre-existent UI components to use and how they should behave.
            Example: If the BCT is 'Prompt' and the Motivator is 'Belonging', 
            you might suggest a 'Push Notification' that mentions a peer group.
            """
        if agreed_plan:
            base = f"""
            Use the following agreed BCT list and BCT→Motivator mapping as the source of truth:

            {agreed_plan}

            """ + base
        if revision_feedback:
            base += f"""

            [REVISION ROUND] The persona tester requested changes. Use this feedback to improve your UI proposal:
            {revision_feedback}
            """
        return Task(
            description=base.strip(),
            expected_output="A technical list of UI Components, their triggers, and their purpose.",
            agent=agent
        )

    def persona_validation_task(self, agent, diagnosis):
        return Task(
            description=f"""
            You are mediating as the patient voice (someone with {diagnosis}).
            You have been given the UI Strategist's proposed UI composition (components, triggers, purpose).
            Your job: Decide if this UI serves the patient well.
            - If the flow is helpful, not annoying, and aligned with the care plan, output APPROVED and then provide the final UI blueprint in this format:
              UI Components: [list components and triggers]
              Why this UI works for me: [brief patient-endorsed rationale]
            - If something is off (annoying, confusing, or misaligned), output REVISION_NEEDED
              and clear, brief feedback for the UI Strategist so they can revise the proposal.
            """,
            expected_output="Either APPROVED followed by the UI blueprint sections, or REVISION_NEEDED with specific feedback for the UI Strategist.",
            agent=agent
        )

    def one_page_app_description_task(self, agent, agreed_ui_blueprint):
        return Task(
            description=f"""
            You have been given the agreed UI blueprint from the UI Strategist and the Patient Persona Tester.
            It includes the UI components, triggers, purpose, and why the UI works for the patient.

            Agreed UI blueprint:
            ---
            {agreed_ui_blueprint}
            ---

            Your job: Write a thorough, section-by-section description of how the one-page website or app should look and behave.
            Cover: above-the-fold hero, each major section, every component (placement and behavior), tone and copy guidelines,
            key interactions (click, scroll, notifications), and visual hierarchy for mobile and desktop.
            Write so a developer or designer can build the one-page app from your description alone—be specific and concrete.
            """,
            expected_output="A complete, structured description of the one-page app: layout, sections, components, copy tone, interactions, and visual hierarchy—with clear headings and no ambiguity.",
            agent=agent
        )

    def selection_shortlist_task(self, agent, agreed_plan, agreed_ui_blueprint):
        return Task(
            description=f"""
            You have two inputs below. Extract and list ONLY the selected items for debugging.

            AGREED CARE PLAN (Phase 1):
            ---
            {agreed_plan}
            ---

            AGREED UI BLUEPRINT (Phase 2):
            ---
            {agreed_ui_blueprint}
            ---

            Output a shortlist in this exact format (use bullet points or commas for each list):

            **BCTs selected:** [list the behavior change techniques that were agreed]
            **Motivators selected:** [list the process motivators that were agreed, one per BCT or combined]
            **UI components selected:** [list the UI components that were agreed, e.g. Progress Bars, Push Notifications, etc.]

            Be concise: only names/labels, no explanations.
            """,
            expected_output="Three lines: BCTs selected, Motivators selected, UI components selected—each a short list of names only.",
            agent=agent
        )