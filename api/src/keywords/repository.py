from sqlalchemy import delete, select, update, and_, or_, func, extract
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
import uuid
from datetime import datetime, date
from typing import Optional

from api.core.exceptions import AlreadyExistsException, NotFoundException, ValidationException
from api.src.keywords.models import (
    Domain,
    Keyword,
    KeywordHistory,
    KeywordHistorySearch,
    Niche,
    Subniche,
)
from api.src.keywords.schemas import (
    DomainCreate,
    DomainUpdate,
    KeywordCreate,
    KeywordHistoryCreate,
    KeywordHistorySearchCreate,
    KeywordHistoryUpdate,
    KeywordHistorySearchUpdate,
    KeywordUpdate,
    NicheCreate,
    NicheUpdate,
    SubnicheCreate,
    SubnicheUpdate,
)


# ===== Domain Repository =====
class DomainRepository:
    """Repository for handling domain database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, domain_data: DomainCreate, user_id: str) -> Domain:
        """Create a new domain."""
        domain_dict = domain_data.model_dump()
        domain_dict["created_by"] = user_id
        
        domain = Domain(**domain_dict)
        try:
            self.session.add(domain)
            await self.session.commit()
            await self.session.refresh(domain)
            return domain
        except IntegrityError:
            await self.session.rollback()
            raise AlreadyExistsException(
                f"Domain with name {domain_data.name} already exists"
            )

    async def get_by_id(self, domain_id: uuid.UUID) -> Domain:
        """Get domain by ID."""
        query = select(Domain).where(Domain.id == domain_id)
        result = await self.session.execute(query)
        domain = result.scalar_one_or_none()

        if not domain:
            raise NotFoundException(f"Domain with id {domain_id} not found")
        return domain

    async def get_all(self) -> list[Domain]:
        """Get all domains."""
        query = select(Domain)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update(self, domain_id: uuid.UUID, domain_data: DomainUpdate, user_id: str) -> Domain:
        """Update domain by ID."""
        update_data = domain_data.model_dump(exclude_unset=True)
        if not update_data:
            raise ValueError("No fields to update")

        update_data["updated_by"] = user_id
        
        query = update(Domain).where(Domain.id == domain_id).values(**update_data)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Domain with id {domain_id} not found")

        await self.session.commit()
        return await self.get_by_id(domain_id)

    async def delete(self, domain_id: uuid.UUID) -> None:
        """Delete domain by ID."""
        query = delete(Domain).where(Domain.id == domain_id)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Domain with id {domain_id} not found")

        await self.session.commit()


# ===== Niche Repository =====
class NicheRepository:
    """Repository for handling niche database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, niche_data: NicheCreate, user_id: str) -> Niche:
        """Create a new niche."""
        # Validate domain exists
        domain_query = select(Domain).where(Domain.id == niche_data.domain_id)
        domain_result = await self.session.execute(domain_query)
        domain = domain_result.scalar_one_or_none()
        
        if not domain:
            raise ValidationException(f"Domain with id {niche_data.domain_id} does not exist")
        
        niche_dict = niche_data.model_dump()
        niche_dict["created_by"] = user_id
        
        niche = Niche(**niche_dict)
        try:
            self.session.add(niche)
            await self.session.commit()
            await self.session.refresh(niche)
            return niche
        except IntegrityError:
            await self.session.rollback()
            raise AlreadyExistsException(
                f"Niche with name {niche_data.name} already exists"
            )

    async def get_by_id(self, niche_id: uuid.UUID) -> Niche:
        """Get niche by ID."""
        query = select(Niche).where(Niche.id == niche_id)
        result = await self.session.execute(query)
        niche = result.scalar_one_or_none()

        if not niche:
            raise NotFoundException(f"Niche with id {niche_id} not found")
        return niche

    async def get_all(self) -> list[Niche]:
        """Get all niches."""
        query = select(Niche)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_domain_id(self, domain_id: uuid.UUID) -> list[Niche]:
        """Get niches by domain ID."""
        query = select(Niche).where(Niche.domain_id == domain_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update(self, niche_id: uuid.UUID, niche_data: NicheUpdate, user_id: str) -> Niche:
        """Update niche by ID."""
        update_data = niche_data.model_dump(exclude_unset=True)
        if not update_data:
            raise ValueError("No fields to update")

        update_data["updated_by"] = user_id

        # Validate domain exists if domain_id is being updated
        if "domain_id" in update_data:
            domain_query = select(Domain).where(Domain.id == update_data["domain_id"])
            domain_result = await self.session.execute(domain_query)
            domain = domain_result.scalar_one_or_none()
            
            if not domain:
                raise ValidationException(f"Domain with id {update_data['domain_id']} does not exist")

        query = update(Niche).where(Niche.id == niche_id).values(**update_data)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Niche with id {niche_id} not found")

        await self.session.commit()
        return await self.get_by_id(niche_id)

    async def delete(self, niche_id: uuid.UUID) -> None:
        """Delete niche by ID."""
        query = delete(Niche).where(Niche.id == niche_id)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Niche with id {niche_id} not found")

        await self.session.commit()


# ===== Subniche Repository =====
class SubnicheRepository:
    """Repository for handling subniche database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, subniche_data: SubnicheCreate, user_id: str) -> Subniche:
        """Create a new subniche."""
        # Validate niche exists
        niche_query = select(Niche).where(Niche.id == subniche_data.niche_id)
        niche_result = await self.session.execute(niche_query)
        niche = niche_result.scalar_one_or_none()
        
        if not niche:
            raise ValidationException(f"Niche with id {subniche_data.niche_id} does not exist")
        
        subniche_dict = subniche_data.model_dump()
        subniche_dict["created_by"] = user_id
        
        subniche = Subniche(**subniche_dict)
        try:
            self.session.add(subniche)
            await self.session.commit()
            await self.session.refresh(subniche)
            return subniche
        except IntegrityError:
            await self.session.rollback()
            raise AlreadyExistsException(
                f"Subniche with name {subniche_data.name} already exists"
            )

    async def get_by_id(self, subniche_id: uuid.UUID) -> Subniche:
        """Get subniche by ID."""
        query = select(Subniche).where(Subniche.id == subniche_id)
        result = await self.session.execute(query)
        subniche = result.scalar_one_or_none()

        if not subniche:
            raise NotFoundException(f"Subniche with id {subniche_id} not found")
        return subniche

    async def get_all(self) -> list[Subniche]:
        """Get all subniches."""
        query = select(Subniche)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_niche_id(self, niche_id: uuid.UUID) -> list[Subniche]:
        """Get subniches by niche ID."""
        query = select(Subniche).where(Subniche.niche_id == niche_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update(self, subniche_id: uuid.UUID, subniche_data: SubnicheUpdate, user_id: str) -> Subniche:
        """Update subniche by ID."""
        update_data = subniche_data.model_dump(exclude_unset=True)
        if not update_data:
            raise ValueError("No fields to update")

        update_data["updated_by"] = user_id

        # Validate niche exists if niche_id is being updated
        if "niche_id" in update_data:
            niche_query = select(Niche).where(Niche.id == update_data["niche_id"])
            niche_result = await self.session.execute(niche_query)
            niche = niche_result.scalar_one_or_none()
            
            if not niche:
                raise ValidationException(f"Niche with id {update_data['niche_id']} does not exist")

        query = update(Subniche).where(Subniche.id == subniche_id).values(**update_data)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Subniche with id {subniche_id} not found")

        await self.session.commit()
        return await self.get_by_id(subniche_id)

    async def delete(self, subniche_id: uuid.UUID) -> None:
        """Delete subniche by ID."""
        query = delete(Subniche).where(Subniche.id == subniche_id)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Subniche with id {subniche_id} not found")

        await self.session.commit()


# ===== Keyword Repository =====
class KeywordRepository:
    """Repository for handling keyword database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, keyword_data: KeywordCreate, user_id: str) -> Keyword:
        """Create a new keyword."""
        # Validate domain exists
        domain_query = select(Domain).where(Domain.id == keyword_data.domain_id)
        domain_result = await self.session.execute(domain_query)
        domain = domain_result.scalar_one_or_none()
        
        if not domain:
            raise ValidationException(f"Domain with id {keyword_data.domain_id} does not exist")
        
        # Validate niche exists
        niche_query = select(Niche).where(Niche.id == keyword_data.niche_id)
        niche_result = await self.session.execute(niche_query)
        niche = niche_result.scalar_one_or_none()
        
        if not niche:
            raise ValidationException(f"Niche with id {keyword_data.niche_id} does not exist")
        
        # Validate subniche exists if provided
        if keyword_data.sub_niche_id:
            subniche_query = select(Subniche).where(Subniche.id == keyword_data.sub_niche_id)
            subniche_result = await self.session.execute(subniche_query)
            subniche = subniche_result.scalar_one_or_none()
            
            if not subniche:
                raise ValidationException(f"Subniche with id {keyword_data.sub_niche_id} does not exist")
        
        # Add user information
        keyword_dict = keyword_data.model_dump()
        keyword_dict["created_by"] = user_id
        keyword_dict["project_staff_id"] = user_id
        
        keyword = Keyword(**keyword_dict)
        try:
            self.session.add(keyword)
            await self.session.commit()
            await self.session.refresh(keyword)
            
            # Create keyword history record for INSERT action
            history_data = {
                "history_action": "INSERT",
                "keyword_id": keyword.id,
                "prefix": keyword.prefix,
                "main_keyword": keyword.main_keyword,
                "suffix": keyword.suffix,
                "scan_platform": keyword.scan_platform,
                "total_links_scanned": keyword.total_links_scanned,
                "status": keyword.status,
                "favorite": keyword.favorite,
                "scheduler_config": keyword.scheduler_config,
                "created_at": keyword.created_at,
                "updated_at": keyword.updated_at,
                "created_by": keyword.created_by,
                "updated_by": keyword.updated_by,
                "domain_id": keyword.domain_id,
                "niche_id": keyword.niche_id,
                "sub_niche_id": keyword.sub_niche_id,
                "project_staff_id": keyword.project_staff_id,
            }
            
            history = KeywordHistory(**history_data)
            self.session.add(history)
            await self.session.commit()
            
            return keyword
        except IntegrityError:
            await self.session.rollback()
            raise AlreadyExistsException(
                f"Keyword with full_keyword {keyword_data.full_keyword} already exists"
            )

    async def get_by_id(self, keyword_id: uuid.UUID) -> Keyword:
        """Get keyword by ID."""
        query = select(Keyword).where(Keyword.id == keyword_id)
        result = await self.session.execute(query)
        keyword = result.scalar_one_or_none()

        if not keyword:
            raise NotFoundException(f"Keyword with id {keyword_id} not found")
        return keyword

    async def get_all(self, user_id: str, is_leader: bool = False) -> list[Keyword]:
        """Get all keywords based on user role."""
        if is_leader:
            # Leaders can see all keywords
            query = select(Keyword)
        else:
            # Staff can only see their own keywords
            query = select(Keyword).where(Keyword.project_staff_id == user_id)
            
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_domain_id(self, domain_id: uuid.UUID) -> list[Keyword]:
        """Get keywords by domain ID."""
        query = select(Keyword).where(Keyword.domain_id == domain_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_niche_id(self, niche_id: uuid.UUID) -> list[Keyword]:
        """Get keywords by niche ID."""
        query = select(Keyword).where(Keyword.niche_id == niche_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_subniche_id(self, subniche_id: uuid.UUID) -> list[Keyword]:
        """Get keywords by subniche ID."""
        query = select(Keyword).where(Keyword.sub_niche_id == subniche_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())



    async def get_favorites(self) -> list[Keyword]:
        """Get favorite keywords."""
        query = select(Keyword).where(Keyword.favorite == True)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_all_with_filters_and_pagination(
        self,
        user_id: str,
        is_leader: bool = False,
        domain_id: Optional[uuid.UUID] = None,
        niche_id: Optional[uuid.UUID] = None,
        sub_niche_id: Optional[uuid.UUID] = None,
        project_staff_id: Optional[uuid.UUID] = None,
        status: Optional[str] = None,
        status_run: Optional[str] = None,
        favorite: Optional[bool] = None,
        created_at_month: Optional[int] = None,
        created_at_year: Optional[int] = None,
        search: Optional[str] = None,
        page: int = 1,
        limit: int = 10
    ) -> tuple[list[Keyword], int]:
        """Get keywords with filters and pagination."""
        # Build base query with eager loading of relationships
        query = select(Keyword).options(
            selectinload(Keyword.domain),
            selectinload(Keyword.niche),
            selectinload(Keyword.subniche)
        )
        
        # Apply user role filter
        if not is_leader:
            query = query.where(Keyword.project_staff_id == user_id)
        
        # Apply filters
        filters = []
        
        if domain_id:
            filters.append(Keyword.domain_id == domain_id)
        
        if niche_id:
            filters.append(Keyword.niche_id == niche_id)
        
        if sub_niche_id:
            filters.append(Keyword.sub_niche_id == sub_niche_id)
        
        if project_staff_id:
            filters.append(Keyword.project_staff_id == project_staff_id)
        
        if status:
            filters.append(Keyword.status == status)
        
        if status_run:
            filters.append(Keyword.status_run == status_run)
        
        if favorite is not None:
            filters.append(Keyword.favorite == favorite)
        
        if created_at_month and created_at_year:
            filters.append(
                and_(
                    extract('month', Keyword.created_at) == created_at_month,
                    extract('year', Keyword.created_at) == created_at_year
                )
            )
        
        if search:
            filters.append(Keyword.full_keyword.ilike(f"%{search}%"))
        
        if filters:
            query = query.where(and_(*filters))
        
        # Get total count for pagination
        count_query = select(func.count()).select_from(query.subquery())
        count_result = await self.session.execute(count_query)
        total_items = count_result.scalar()
        
        # Apply pagination
        offset = (page - 1) * limit
        query = query.offset(offset).limit(limit)
        
        # Execute query
        result = await self.session.execute(query)
        keywords = list(result.scalars().all())
        
        return keywords, total_items

    async def update(self, keyword_id: uuid.UUID, keyword_data: KeywordUpdate, user_id: str) -> Keyword:
        """Update keyword by ID."""
        # Get the current keyword data before update
        current_keyword = await self.get_by_id(keyword_id)
        
        update_data = keyword_data.model_dump(exclude_unset=True)
        if not update_data:
            raise ValueError("No fields to update")

        # Add user information
        update_data["updated_by"] = user_id
        
        # Validate foreign keys if they are being updated
        if "domain_id" in update_data:
            domain_query = select(Domain).where(Domain.id == update_data["domain_id"])
            domain_result = await self.session.execute(domain_query)
            domain = domain_result.scalar_one_or_none()
            
            if not domain:
                raise ValidationException(f"Domain with id {update_data['domain_id']} does not exist")
        
        if "niche_id" in update_data:
            niche_query = select(Niche).where(Niche.id == update_data["niche_id"])
            niche_result = await self.session.execute(niche_query)
            niche = niche_result.scalar_one_or_none()
            
            if not niche:
                raise ValidationException(f"Niche with id {update_data['niche_id']} does not exist")
        
        if "sub_niche_id" in update_data and update_data["sub_niche_id"]:
            subniche_query = select(Subniche).where(Subniche.id == update_data["sub_niche_id"])
            subniche_result = await self.session.execute(subniche_query)
            subniche = subniche_result.scalar_one_or_none()
            
            if not subniche:
                raise ValidationException(f"Subniche with id {update_data['sub_niche_id']} does not exist")

        query = update(Keyword).where(Keyword.id == keyword_id).values(**update_data)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Keyword with id {keyword_id} not found")

        await self.session.commit()
        
        # Get updated keyword
        updated_keyword = await self.get_by_id(keyword_id)
        
        # Create keyword history record for UPDATE action
        history_data = {
            "history_action": "UPDATE",
            "keyword_id": updated_keyword.id,
            "prefix": updated_keyword.prefix,
            "main_keyword": updated_keyword.main_keyword,
            "suffix": updated_keyword.suffix,
            "scan_platform": updated_keyword.scan_platform,
            "total_links_scanned": updated_keyword.total_links_scanned,
            "status": updated_keyword.status,
            "favorite": updated_keyword.favorite,
            "scheduler_config": updated_keyword.scheduler_config,
            "created_at": updated_keyword.created_at,
            "updated_at": updated_keyword.updated_at,
            "created_by": updated_keyword.created_by,
            "updated_by": updated_keyword.updated_by,
            "domain_id": updated_keyword.domain_id,
            "niche_id": updated_keyword.niche_id,
            "sub_niche_id": updated_keyword.sub_niche_id,
            "project_staff_id": updated_keyword.project_staff_id,
        }
        
        history = KeywordHistory(**history_data)
        self.session.add(history)
        await self.session.commit()
        
        return updated_keyword

    async def delete(self, keyword_id: uuid.UUID) -> None:
        """Delete keyword by ID."""
        # Get the keyword data before deletion
        keyword = await self.get_by_id(keyword_id)
        
        # Create keyword history record for DELETE action
        history_data = {
            "history_action": "DELETE",
            "keyword_id": keyword.id,
            "prefix": keyword.prefix,
            "main_keyword": keyword.main_keyword,
            "suffix": keyword.suffix,
            "scan_platform": keyword.scan_platform,
            "total_links_scanned": keyword.total_links_scanned,
            "status": keyword.status,
            "favorite": keyword.favorite,
            "scheduler_config": keyword.scheduler_config,
            "created_at": keyword.created_at,
            "updated_at": keyword.updated_at,
            "domain_id": keyword.domain_id,
            "niche_id": keyword.niche_id,
            "sub_niche_id": keyword.sub_niche_id,
        }
        
        history = KeywordHistory(**history_data)
        self.session.add(history)
        await self.session.commit()
        
        # Now delete the keyword
        query = delete(Keyword).where(Keyword.id == keyword_id)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Keyword with id {keyword_id} not found")

        await self.session.commit()


# ===== Keyword History Search Repository =====
class KeywordHistorySearchRepository:
    """Repository for handling keyword history search database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, history_data: KeywordHistorySearchCreate) -> KeywordHistorySearch:
        """Create a new keyword history search."""
        # Validate keyword exists
        keyword_query = select(Keyword).where(Keyword.id == history_data.keyword_id)
        keyword_result = await self.session.execute(keyword_query)
        keyword = keyword_result.scalar_one_or_none()
        
        if not keyword:
            raise ValidationException(f"Keyword with id {history_data.keyword_id} does not exist")

        history = KeywordHistorySearch(**history_data.model_dump())
        try:
            self.session.add(history)
            await self.session.commit()
            await self.session.refresh(history)
            return history
        except IntegrityError:
            await self.session.rollback()
            raise AlreadyExistsException("Failed to create keyword history search")

    async def get_by_id(self, history_id: uuid.UUID) -> KeywordHistorySearch:
        """Get keyword history search by ID."""
        query = select(KeywordHistorySearch).where(KeywordHistorySearch.id == history_id)
        result = await self.session.execute(query)
        history = result.scalar_one_or_none()

        if not history:
            raise NotFoundException(f"Keyword history search with id {history_id} not found")
        return history

    async def get_all(self) -> list[KeywordHistorySearch]:
        """Get all keyword history searches."""
        query = select(KeywordHistorySearch)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_keyword_id(self, keyword_id: uuid.UUID) -> list[KeywordHistorySearch]:
        """Get keyword history searches by keyword ID."""
        query = select(KeywordHistorySearch).where(KeywordHistorySearch.keyword_id == keyword_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update(self, history_id: uuid.UUID, history_data: KeywordHistorySearchUpdate) -> KeywordHistorySearch:
        """Update keyword history search by ID."""
        update_data = history_data.model_dump(exclude_unset=True)
        if not update_data:
            raise ValueError("No fields to update")

        # Validate keyword exists if keyword_id is being updated
        if "keyword_id" in update_data:
            keyword_query = select(Keyword).where(Keyword.id == update_data["keyword_id"])
            keyword_result = await self.session.execute(keyword_query)
            keyword = keyword_result.scalar_one_or_none()
            
            if not keyword:
                raise ValidationException(f"Keyword with id {update_data['keyword_id']} does not exist")
        
        query = update(KeywordHistorySearch).where(KeywordHistorySearch.id == history_id).values(**update_data)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Keyword history search with id {history_id} not found")

        await self.session.commit()
        return await self.get_by_id(history_id)

    async def delete(self, history_id: uuid.UUID) -> None:
        """Delete keyword history search by ID."""
        query = delete(KeywordHistorySearch).where(KeywordHistorySearch.id == history_id)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Keyword history search with id {history_id} not found")

        await self.session.commit()


# ===== Keyword History Repository =====
class KeywordHistoryRepository:
    """Repository for handling keyword history database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, history_data: KeywordHistoryCreate) -> KeywordHistory:
        """Create a new keyword history."""
        # Validate keyword exists
        keyword_query = select(Keyword).where(Keyword.id == history_data.keyword_id)
        keyword_result = await self.session.execute(keyword_query)
        keyword = keyword_result.scalar_one_or_none()
        
        if not keyword:
            raise ValidationException(f"Keyword with id {history_data.keyword_id} does not exist")
        
        history = KeywordHistory(**history_data.model_dump())
        try:
            self.session.add(history)
            await self.session.commit()
            await self.session.refresh(history)
            return history
        except IntegrityError:
            await self.session.rollback()
            raise AlreadyExistsException("Failed to create keyword history")

    async def get_by_id(self, history_id: uuid.UUID) -> KeywordHistory:
        """Get keyword history by ID."""
        query = select(KeywordHistory).where(KeywordHistory.id == history_id)
        result = await self.session.execute(query)
        history = result.scalar_one_or_none()

        if not history:
            raise NotFoundException(f"Keyword history with id {history_id} not found")
        return history

    async def get_all(self) -> list[KeywordHistory]:
        """Get all keyword histories."""
        query = select(KeywordHistory)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_keyword_id(self, keyword_id: uuid.UUID) -> list[KeywordHistory]:
        """Get keyword histories by keyword ID."""
        query = select(KeywordHistory).where(KeywordHistory.keyword_id == keyword_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update(self, history_id: uuid.UUID, history_data: KeywordHistoryUpdate) -> KeywordHistory:
        """Update keyword history by ID."""
        update_data = history_data.model_dump(exclude_unset=True)
        if not update_data:
            raise ValueError("No fields to update")

        # Validate keyword exists if keyword_id is being updated
        if "keyword_id" in update_data:
            keyword_query = select(Keyword).where(Keyword.id == update_data["keyword_id"])
            keyword_result = await self.session.execute(keyword_query)
            keyword = keyword_result.scalar_one_or_none()
            
            if not keyword:
                raise ValidationException(f"Keyword with id {update_data['keyword_id']} does not exist")
        
        query = update(KeywordHistory).where(KeywordHistory.id == history_id).values(**update_data)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Keyword history with id {history_id} not found")

        await self.session.commit()
        return await self.get_by_id(history_id)

    async def delete(self, history_id: uuid.UUID) -> None:
        """Delete keyword history by ID."""
        query = delete(KeywordHistory).where(KeywordHistory.id == history_id)
        result = await self.session.execute(query)

        if result.rowcount == 0:
            raise NotFoundException(f"Keyword history with id {history_id} not found")

        await self.session.commit() 