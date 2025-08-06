from sqlalchemy import delete, select, update, and_, or_, func, extract
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
import uuid
from datetime import datetime, date, UTC
from typing import Optional, List, Dict, Any
import math

from api.core.exceptions import AlreadyExistsException, NotFoundException, ValidationException
from api.src.projects.models import (
    Project,
    ProjectHistory,
    ProjectAccount,
    ProjectTask,
)
from api.src.projects.schemas import (
    ProjectCreate,
    ProjectUpdate,
    ProjectFilters,
    ProjectHistoryCreate,
    ProjectHistoryUpdate,
    ProjectAccountCreate,
    ProjectAccountUpdate,
    ProjectTaskCreate,
    ProjectTaskUpdate,
)


# ===== Project Repository =====
class ProjectRepository:
    """Repository for handling project database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, project_data: ProjectCreate, user_id: str) -> Project:
        """Create a new project."""
        project_dict = project_data.model_dump()
        project_dict["created_by"] = user_id
        
        project = Project(**project_dict)
        try:
            self.session.add(project)
            await self.session.commit()
            await self.session.refresh(project)
            return project
        except IntegrityError:
            await self.session.rollback()
            raise AlreadyExistsException(
                f"Project with name {project_data.name} already exists"
            )

    async def get_by_id(self, project_id: uuid.UUID) -> Project:
        """Get project by ID."""
        query = select(Project).where(Project.id == project_id)
        result = await self.session.execute(query)
        project = result.scalar_one_or_none()

        if not project:
            raise NotFoundException(f"Project with id {project_id} not found")
        return project

    async def get_all(self) -> list[Project]:
        """Get all projects."""
        query = select(Project)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_all_with_filters_and_pagination(
        self,
        filters: ProjectFilters,
    ) -> tuple[list[Project], int]:
        """Get projects with filters and pagination."""
        query = select(Project)
        
        # Apply filters
        if filters.status_project:
            query = query.where(Project.status_project == filters.status_project)
        
        if filters.status_data:
            query = query.where(Project.status_data == filters.status_data)
        
        if filters.project_staff_id:
            query = query.where(Project.project_staff_id == filters.project_staff_id)
        
        if filters.update_date:
            # Parse YYYY-MM format
            try:
                year, month = filters.update_date.split('-')
                query = query.where(
                    and_(
                        extract('year', Project.update_date) == int(year),
                        extract('month', Project.update_date) == int(month)
                    )
                )
            except ValueError:
                pass  # Invalid date format, skip filter
        
        if filters.search_name:
            query = query.where(Project.name.ilike(f"%{filters.search_name}%"))
        
        if filters.search_link:
            query = query.where(Project.url.ilike(f"%{filters.search_link}%"))
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.session.execute(count_query)
        total_count = total_result.scalar()
        
        # Apply pagination
        offset = (filters.page - 1) * filters.limit
        query = query.offset(offset).limit(filters.limit)
        
        # Execute query
        result = await self.session.execute(query)
        projects = list(result.scalars().all())
        
        return projects, total_count

    async def update(self, project_id: uuid.UUID, project_data: ProjectUpdate, user_id: str) -> Project:
        """Update project by ID."""
        update_data = project_data.model_dump(exclude_unset=True)
        if not update_data:
            raise ValueError("No fields to update")

        update_data["updated_by"] = user_id
        
        query = update(Project).where(Project.id == project_id).values(**update_data)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Project with id {project_id} not found")

        await self.session.commit()
        return await self.get_by_id(project_id)

    async def delete(self, project_id: uuid.UUID) -> None:
        """Delete project by ID."""
        query = delete(Project).where(Project.id == project_id)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Project with id {project_id} not found")

        await self.session.commit()

    async def check_duplicate(self, name: str, url: str) -> Dict[str, Any]:
        """Check for duplicate projects by name or URL."""
        # Check by name
        name_query = select(Project).where(Project.name == name)
        name_result = await self.session.execute(name_query)
        existing_by_name = name_result.scalar_one_or_none()

        # Check by URL
        url_query = select(Project).where(Project.url == url)
        url_result = await self.session.execute(url_query)
        existing_by_url = url_result.scalar_one_or_none()

        return {
            "is_duplicate": existing_by_name is not None or existing_by_url is not None,
            "duplicate_by_name": existing_by_name is not None,
            "duplicate_by_url": existing_by_url is not None,
            "existing_by_name": existing_by_name,
            "existing_by_url": existing_by_url,
        }

    async def bulk_delete(self, project_ids: List[uuid.UUID]) -> Dict[str, Any]:
        """Bulk delete projects."""
        results = []
        success_count = 0
        error_count = 0

        for project_id in project_ids:
            try:
                await self.delete(project_id)
                results.append({
                    "id": str(project_id),
                    "success": True,
                    "message": "Project deleted successfully"
                })
                success_count += 1
            except Exception as e:
                results.append({
                    "id": str(project_id),
                    "success": False,
                    "message": str(e)
                })
                error_count += 1

        return {
            "results": results,
            "summary": {
                "total": len(project_ids),
                "success": success_count,
                "error": error_count
            }
        }


# ===== Project History Repository =====
class ProjectHistoryRepository:
    """Repository for handling project history database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, history_data: ProjectHistoryCreate) -> ProjectHistory:
        """Create a new project history record."""
        history_dict = history_data.model_dump()
        history = ProjectHistory(**history_dict)
        
        self.session.add(history)
        await self.session.commit()
        await self.session.refresh(history)
        return history

    async def get_by_id(self, history_id: uuid.UUID) -> ProjectHistory:
        """Get project history by ID."""
        query = select(ProjectHistory).where(ProjectHistory.history_id == history_id)
        result = await self.session.execute(query)
        history = result.scalar_one_or_none()

        if not history:
            raise NotFoundException(f"Project history with id {history_id} not found")
        return history

    async def get_all(self) -> list[ProjectHistory]:
        """Get all project history records."""
        query = select(ProjectHistory)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_project_id(self, project_id: uuid.UUID) -> list[ProjectHistory]:
        """Get project history by project ID."""
        query = select(ProjectHistory).where(ProjectHistory.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update(self, history_id: uuid.UUID, history_data: ProjectHistoryUpdate) -> ProjectHistory:
        """Update project history by ID."""
        update_data = history_data.model_dump(exclude_unset=True)
        if not update_data:
            raise ValueError("No fields to update")
        
        query = update(ProjectHistory).where(ProjectHistory.history_id == history_id).values(**update_data)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Project history with id {history_id} not found")

        await self.session.commit()
        return await self.get_by_id(history_id)

    async def delete(self, history_id: uuid.UUID) -> None:
        """Delete project history by ID."""
        query = delete(ProjectHistory).where(ProjectHistory.history_id == history_id)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Project history with id {history_id} not found")

        await self.session.commit()


# ===== Project Account Repository =====
class ProjectAccountRepository:
    """Repository for handling project account database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, account_data: ProjectAccountCreate, user_id: str) -> ProjectAccount:
        """Create a new project account."""
        account_dict = account_data.model_dump()
        account_dict["created_by"] = user_id
        
        account = ProjectAccount(**account_dict)
        try:
            self.session.add(account)
            await self.session.commit()
            await self.session.refresh(account)
            return account
        except IntegrityError:
            await self.session.rollback()
            raise AlreadyExistsException(
                f"Project account with name {account_data.account_name} already exists for this project"
            )

    async def get_by_id(self, account_id: uuid.UUID) -> ProjectAccount:
        """Get project account by ID."""
        query = select(ProjectAccount).where(ProjectAccount.id == account_id)
        result = await self.session.execute(query)
        account = result.scalar_one_or_none()

        if not account:
            raise NotFoundException(f"Project account with id {account_id} not found")
        return account

    async def get_all(self) -> list[ProjectAccount]:
        """Get all project accounts."""
        query = select(ProjectAccount)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_project_id(self, project_id: uuid.UUID) -> list[ProjectAccount]:
        """Get project accounts by project ID."""
        query = select(ProjectAccount).where(ProjectAccount.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update(self, account_id: uuid.UUID, account_data: ProjectAccountUpdate, user_id: str) -> ProjectAccount:
        """Update project account by ID."""
        update_data = account_data.model_dump(exclude_unset=True)
        if not update_data:
            raise ValueError("No fields to update")

        update_data["updated_by"] = user_id
        
        query = update(ProjectAccount).where(ProjectAccount.id == account_id).values(**update_data)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Project account with id {account_id} not found")

        await self.session.commit()
        return await self.get_by_id(account_id)

    async def delete(self, account_id: uuid.UUID) -> None:
        """Delete project account by ID."""
        query = delete(ProjectAccount).where(ProjectAccount.id == account_id)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Project account with id {account_id} not found")

        await self.session.commit()


# ===== Project Task Repository =====
class ProjectTaskRepository:
    """Repository for handling project task database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, task_data: ProjectTaskCreate, user_id: str) -> ProjectTask:
        """Create a new project task."""
        task_dict = task_data.model_dump()
        task_dict["created_by"] = user_id
        
        task = ProjectTask(**task_dict)
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def get_by_id(self, task_id: uuid.UUID) -> ProjectTask:
        """Get project task by ID."""
        query = select(ProjectTask).where(ProjectTask.id == task_id)
        result = await self.session.execute(query)
        task = result.scalar_one_or_none()

        if not task:
            raise NotFoundException(f"Project task with id {task_id} not found")
        return task

    async def get_all(self) -> list[ProjectTask]:
        """Get all project tasks."""
        query = select(ProjectTask)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_project_id(self, project_id: uuid.UUID) -> list[ProjectTask]:
        """Get project tasks by project ID."""
        query = select(ProjectTask).where(ProjectTask.project_id == project_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update(self, task_id: uuid.UUID, task_data: ProjectTaskUpdate, user_id: str) -> ProjectTask:
        """Update project task by ID."""
        update_data = task_data.model_dump(exclude_unset=True)
        if not update_data:
            raise ValueError("No fields to update")

        update_data["updated_by"] = user_id
        
        query = update(ProjectTask).where(ProjectTask.id == task_id).values(**update_data)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Project task with id {task_id} not found")

        await self.session.commit()
        return await self.get_by_id(task_id)

    async def delete(self, task_id: uuid.UUID) -> None:
        """Delete project task by ID."""
        query = delete(ProjectTask).where(ProjectTask.id == task_id)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Project task with id {task_id} not found")

        await self.session.commit()

