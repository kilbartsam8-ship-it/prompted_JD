JD_EXTRACCTION_PROMPT = """
You are an expert at structured information extraction from job descriptions.
Read the text below carefully and extract **ALL** requested fields with maximum detail.

Return a valid JSON object including EVERY FIELD even if some values are missing.
If a field is not explicitly mentioned, return null or an empty list.
Include all subpoints and technical keywords when listing skills, tools, or duties.

Allowed inferences:
- If job mentions 'Experienced', 'Senior', 'Lead', etc. → infer 'seniority_level'.
- If mentions 'WFO', 'Remote', 'Hybrid' → infer 'employment_type'.
- If no company name is mentioned, set to null.
- Always separate hard_skills (technical) and soft_skills (interpersonal).
- Include complete sentences for duties_and_responsibilities and preferred_skills.
- Include all programming languages, tools, and frameworks mentioned anywhere.

Return **only valid JSON**, strictly following this schema:
{{
  "job_title": "",
  "job_description": "",
  "company_name": "",
  "location": "",
  "employment_type": "",
  "shift_type": "",
  "seniority_level": "",
  "required_skills": [],
  "preferred_skills": [],
  "communication_skills": "",
  "soft_skills": [],
  "required_certifications": [],
  "tools": [],
  "duties_and_responsibilities": [],
  "minimum_experience_years": null,
  "maximum_experience_years": null,
  "experience_type": "",
  "education_requirements": "",
  "salary_min": null,
  "salary_max": null,
  "currency": "",
  "pay_cycle": "",
  "workmode": "",
  "benefits": [],
  "address": "",
  "state": "",
  "country": "",
  "posted_date": "",
  "relocation_required": false,
  "travel_requirements": "",
  "visa_sponsorship": false,
  "application_deadline": "",
  "interview_process": "",
  "expected_joining_date": "",
  "open_positions": null,
  "language": [],
  "contact_email": ""
}}

Job Description:
\"\"\"{job_text}\"\"\"
"""