from sqlmodel import Session

from app import crud
from app.models import Application, ApplicationCreate
from tests.utils.user import create_random_user
from tests.utils.utils import random_lower_string


def create_random_application(db: Session) -> Application:
    user = create_random_user(db)
    owner_id = user.id
    assert owner_id is not None
    application_in = ApplicationCreate(
        company=random_lower_string(),
        role=random_lower_string(),
        status="applied",
        job_url="https://example.com/jobs/123",
        notes=random_lower_string(),
    )
    return crud.create_application(
        session=db, application_in=application_in, owner_id=owner_id
    )
