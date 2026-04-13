from copy import deepcopy

JD_GENERATE_SCHEMA = {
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
    "minimum_experience_years": None,
    "maximum_experience_years": None,
    "experience_type": "",
    "education_requirements": "",
    "salary_min": None,
    "salary_max": None,
    "currency": "",
    "pay_cycle": "",
    "workmode": "",
    "benefits": [],
    "address": "",
    "state": "",
    "country": "",
    "posted_date": "",
    "relocation_required": False,
    "travel_requirements": "",
    "visa_sponsorship": False,
    "application_deadline": "",
    "interview_process": "",
    "expected_joining_date": "",
    "open_positions": None,
    "language": [],
    "contact_email": "",
}

JD_GENERATE_FIELDS = list(JD_GENERATE_SCHEMA.keys())


def default_jd_schema() -> dict:
    return deepcopy(JD_GENERATE_SCHEMA)
