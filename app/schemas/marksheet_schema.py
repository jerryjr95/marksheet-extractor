from pydantic import BaseModel
from typing import List, Optional


class FieldValue(BaseModel):
    value: Optional[str] = None
    confidence: float
    bbox: Optional[List[float]] = None


class Subject(BaseModel):
    subject: FieldValue
    max_marks_or_credits: Optional[FieldValue] = None
    obtained_marks_or_credits: Optional[FieldValue] = None
    grade: Optional[FieldValue] = None


class CandidateDetails(BaseModel):
    name: Optional[FieldValue] = None
    father_name: Optional[FieldValue] = None
    mother_name: Optional[FieldValue] = None
    roll_no: Optional[FieldValue] = None
    registration_no: Optional[FieldValue] = None
    dob: Optional[FieldValue] = None
    exam_year: Optional[FieldValue] = None
    board_university: Optional[FieldValue] = None
    institution: Optional[FieldValue] = None


class MarksheetResponse(BaseModel):
    candidate_details: CandidateDetails
    subjects: List[Subject]
    overall_result: Optional[FieldValue] = None
    overall_grade_or_division: Optional[FieldValue] = None
    issue_date: Optional[FieldValue] = None
    issue_place: Optional[FieldValue] = None
