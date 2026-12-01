"""Reusable CV bullets, referenced by key from a tailor.json (see apply/build_cvs.py).

job1 = current job, job2 = previous job, job3 = earlier job (see EXPERIENCE in cv_builder.py).
Write one bullet per real achievement, with numbers; the tailoring step only picks and orders them.
Everything below is a fictional example.
"""
JOB1 = {
    "lead": "Lead delivery of a portfolio of product initiatives across several engineering teams.",
    "plan": "Own milestones, dependencies and resource plans for cross-functional projects.",
    "agile": "Facilitate agile ceremonies (planning, refinement, reviews, retrospectives) for a product team.",
    "kpi": "Build KPI dashboards that give leadership a weekly view of delivery health.",
    "status": "Run regular status reviews and report progress and risks to senior stakeholders.",
    "change": "Drive adoption of a new internal tool: stakeholder alignment, training and rollout.",
}
JOB2 = {
    "agile": "Supported a product team as Scrum Master: sprint planning, reviews and retrospectives.",
    "backlog": "Worked with Product Owners on user stories and backlog prioritisation.",
    "uat": "Coordinated user acceptance testing for a system rollout across several countries.",
}
JOB3 = {
    "req": "Gathered and documented business requirements for an internal platform.",
    "data": "Analysed operational data and produced monthly performance reports.",
    "process": "Mapped and improved a customer-facing process, reducing handling time.",
}
TOOLS = "Excel, PowerPoint | Jira, Confluence | BI dashboards | Miro, Notion"
