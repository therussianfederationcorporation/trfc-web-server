from fastapi import APIRouter

from app.database import get_database
from app.schemas.form import FormSubmissionCreate, FormSubmissionResponse
from app.services import form_service

router = APIRouter(prefix="/forms", tags=["forms"])


@router.post("/submit", response_model=FormSubmissionResponse, status_code=201)
async def submit_form(body: FormSubmissionCreate) -> FormSubmissionResponse:
    db = get_database()
    result = await form_service.store_form_submission(
        db["form_submissions"],
        fields=body.fields,
        form_name=body.form_name,
    )
    return FormSubmissionResponse(**result)
