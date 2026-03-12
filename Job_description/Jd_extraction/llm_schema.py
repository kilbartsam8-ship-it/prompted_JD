from typing import Any
from pydantic import BaseModel, ConfigDict, Field

class JdExtractionOutput(BaseModel):
    """
    Fields need to be in the same order as the output format of the LLM, otherwise the parsing will fail.
    """
    model_config = ConfigDict(extra="forbid")
    job_title: str = ""
    company_name: str = ""
    location: str = ""
    job_description: str = ""
    employment_type: str = ""
    shift_type: str = ""
    seniority_level: str = ""
    required_skills: list[str, Any] = Field(default_factory=list)
    preferred_skills: list[str, Any] = Field(default_factory=list)
    communication_skills: str = ""
    soft_skills: list[Any] = Field(default_factory=list)
    required_certifications: list[Any] = Field(default_factory=list)
    tools: list[str, Any] = Field(default_factory=list)
    duties_and_responsibilities: list[str] = Field(default_factory=list)
    minimum_experience_years: str = ""
    maximum_experience_years: str = ""
    experience_type: str = ""
    education_requirements: str = ""
    salary_min: str = ""
    salary_max: str = ""
    currency: str = ""
    pay_cycle: str = ""
    workmode: str = ""
    benefits: list[str, Any] = Field(default_factory=list)
    address: str = ""
    state: str = ""
    country: str =""
    posted_date: str =""
    relocation_required: bool = False
    travel_requirements: str = ""
    visa_sponsorship: bool = False
    application_deadline: str = ""
    interview_process: str = ""
    expected_joining_date: str = ""
    open_positions: str = ""
    language: list[str, Any] = Field(default_factory=list)
    contact_email: str = "" 
    