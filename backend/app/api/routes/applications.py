import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from sqlmodel import col, func, select

from app.api.deps import CurrentUser, SessionDep
from app.models import (
    Application,
    ApplicationCreate,
    ApplicationPublic,
    ApplicationUpdate,
    ApplicationsPublic,
    Message,
)

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get("/", response_model=ApplicationsPublic)
def read_applications(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
    status: str | None = None,
) -> Any:
    """
    Retrieve job applications.
    """

    if current_user.is_superuser:
        base_statement = select(Application)
        count_statement = select(func.count()).select_from(Application)
    else:
        base_statement = select(Application).where(
            Application.owner_id == current_user.id
        )
        count_statement = (
            select(func.count())
            .select_from(Application)
            .where(Application.owner_id == current_user.id)
        )

    if status:
        base_statement = base_statement.where(Application.status == status)
        count_statement = count_statement.where(Application.status == status)

    count = session.exec(count_statement).one()
    statement = (
        base_statement.order_by(col(Application.applied_date).desc())
        .offset(skip)
        .limit(limit)
    )
    applications = session.exec(statement).all()

    applications_public = [
        ApplicationPublic.model_validate(application)
        for application in applications
    ]
    return ApplicationsPublic(data=applications_public, count=count)


@router.get("/{id}", response_model=ApplicationPublic)
def read_application(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Any:
    """
    Get a job application by ID.
    """
    application = session.get(Application, id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    if not current_user.is_superuser and (application.owner_id != current_user.id):
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return application


@router.post("/", response_model=ApplicationPublic)
def create_application(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    application_in: ApplicationCreate,
) -> Any:
    """
    Create a new job application.
    """
    application = Application.model_validate(
        application_in, update={"owner_id": current_user.id}
    )
    session.add(application)
    session.commit()
    session.refresh(application)
    return application


@router.put("/{id}", response_model=ApplicationPublic)
def update_application(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    id: uuid.UUID,
    application_in: ApplicationUpdate,
) -> Any:
    """
    Update a job application.
    """
    application = session.get(Application, id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    if not current_user.is_superuser and (application.owner_id != current_user.id):
        raise HTTPException(status_code=403, detail="Not enough permissions")
    update_dict = application_in.model_dump(exclude_unset=True)
    application.sqlmodel_update(update_dict)
    session.add(application)
    session.commit()
    session.refresh(application)
    return application


@router.delete("/{id}")
def delete_application(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Message:
    """
    Delete a job application.
    """
    application = session.get(Application, id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    if not current_user.is_superuser and (application.owner_id != current_user.id):
        raise HTTPException(status_code=403, detail="Not enough permissions")
    session.delete(application)
    session.commit()
    return Message(message="Application deleted successfully")
