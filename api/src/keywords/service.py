import uuid
from typing import Optional

from api.src.keywords.repository import (
    DomainRepository,
    KeywordHistoryRepository,
    KeywordHistorySearchRepository,
    KeywordRepository,
    NicheRepository,
    SubnicheRepository,
)
from api.src.keywords.schemas import (
    DomainCreate,
    DomainResponse,
    DomainUpdate,
    KeywordCreate,
    KeywordHistoryCreate,
    KeywordHistoryResponse,
    KeywordHistorySearchCreate,
    KeywordHistorySearchResponse,
    KeywordHistorySearchUpdate,
    KeywordHistoryUpdate,
    KeywordResponse,
    KeywordResponseWithRelations,
    KeywordUpdate,
    NicheCreate,
    NicheResponse,
    NicheUpdate,
    PaginatedKeywordResponse,
    SubnicheCreate,
    SubnicheResponse,
    SubnicheUpdate,
)


# ===== Domain Service =====
class DomainService:
    """Service layer for domain operations."""

    def __init__(self, repository: DomainRepository):
        self.repository = repository

    async def create_domain(
        self, domain_data: DomainCreate, user_id: str
    ) -> DomainResponse:
        """Create a new domain."""
        domain = await self.repository.create(domain_data, user_id)
        return DomainResponse.model_validate(domain)

    async def get_domain(self, domain_id: uuid.UUID) -> DomainResponse:
        """Get domain by ID."""
        domain = await self.repository.get_by_id(domain_id)
        return DomainResponse.model_validate(domain)

    async def get_all_domains(self) -> list[DomainResponse]:
        """Get all domains."""
        domains = await self.repository.get_all()
        return [DomainResponse.model_validate(domain) for domain in domains]

    async def update_domain(
        self, domain_id: uuid.UUID, domain_data: DomainUpdate, user_id: str
    ) -> DomainResponse:
        """Update domain by ID."""
        domain = await self.repository.update(domain_id, domain_data, user_id)
        return DomainResponse.model_validate(domain)

    async def delete_domain(self, domain_id: uuid.UUID) -> None:
        """Delete domain by ID."""
        await self.repository.delete(domain_id)


# ===== Niche Service =====
class NicheService:
    """Service layer for niche operations."""

    def __init__(self, repository: NicheRepository):
        self.repository = repository

    async def create_niche(
        self, niche_data: NicheCreate, user_id: str
    ) -> NicheResponse:
        """Create a new niche."""
        niche = await self.repository.create(niche_data, user_id)
        return NicheResponse.model_validate(niche)

    async def get_niche(self, niche_id: uuid.UUID) -> NicheResponse:
        """Get niche by ID."""
        niche = await self.repository.get_by_id(niche_id)
        return NicheResponse.model_validate(niche)

    async def get_all_niches(self) -> list[NicheResponse]:
        """Get all niches."""
        niches = await self.repository.get_all()
        return [NicheResponse.model_validate(niche) for niche in niches]

    async def get_niches_by_domain(self, domain_id: uuid.UUID) -> list[NicheResponse]:
        """Get niches by domain ID."""
        niches = await self.repository.get_by_domain_id(domain_id)
        return [NicheResponse.model_validate(niche) for niche in niches]

    async def update_niche(
        self, niche_id: uuid.UUID, niche_data: NicheUpdate, user_id: str
    ) -> NicheResponse:
        """Update niche by ID."""
        niche = await self.repository.update(niche_id, niche_data, user_id)
        return NicheResponse.model_validate(niche)

    async def delete_niche(self, niche_id: uuid.UUID) -> None:
        """Delete niche by ID."""
        await self.repository.delete(niche_id)


# ===== Subniche Service =====
class SubnicheService:
    """Service layer for subniche operations."""

    def __init__(self, repository: SubnicheRepository):
        self.repository = repository

    async def create_subniche(
        self, subniche_data: SubnicheCreate, user_id: str
    ) -> SubnicheResponse:
        """Create a new subniche."""
        subniche = await self.repository.create(subniche_data, user_id)
        return SubnicheResponse.model_validate(subniche)

    async def get_subniche(self, subniche_id: uuid.UUID) -> SubnicheResponse:
        """Get subniche by ID."""
        subniche = await self.repository.get_by_id(subniche_id)
        return SubnicheResponse.model_validate(subniche)

    async def get_all_subniches(self) -> list[SubnicheResponse]:
        """Get all subniches."""
        subniches = await self.repository.get_all()
        return [SubnicheResponse.model_validate(subniche) for subniche in subniches]

    async def get_subniches_by_niche(
        self, niche_id: uuid.UUID
    ) -> list[SubnicheResponse]:
        """Get subniches by niche ID."""
        subniches = await self.repository.get_by_niche_id(niche_id)
        return [SubnicheResponse.model_validate(subniche) for subniche in subniches]

    async def update_subniche(
        self, subniche_id: uuid.UUID, subniche_data: SubnicheUpdate, user_id: str
    ) -> SubnicheResponse:
        """Update subniche by ID."""
        subniche = await self.repository.update(subniche_id, subniche_data, user_id)
        return SubnicheResponse.model_validate(subniche)

    async def delete_subniche(self, subniche_id: uuid.UUID) -> None:
        """Delete subniche by ID."""
        await self.repository.delete(subniche_id)


# ===== Keyword Service =====
class KeywordService:
    """Service layer for keyword operations."""

    def __init__(self, repository: KeywordRepository):
        self.repository = repository

    async def create_keyword(
        self, keyword_data: KeywordCreate, user_id: str
    ) -> KeywordResponse:
        """Create a new keyword."""
        keyword = await self.repository.create(keyword_data, user_id)
        return KeywordResponse.model_validate(keyword)

    async def get_keyword(self, keyword_id: uuid.UUID) -> KeywordResponse:
        """Get keyword by ID."""
        keyword = await self.repository.get_by_id(keyword_id)
        return KeywordResponse.model_validate(keyword)

    async def get_all_keywords(
        self, user_id: str, is_leader: bool = False
    ) -> list[KeywordResponse]:
        """Get all keywords based on user role."""
        keywords = await self.repository.get_all(user_id, is_leader)
        return [KeywordResponse.model_validate(keyword) for keyword in keywords]

    async def get_keywords_by_domain(
        self, domain_id: uuid.UUID
    ) -> list[KeywordResponse]:
        """Get keywords by domain ID."""
        keywords = await self.repository.get_by_domain_id(domain_id)
        return [KeywordResponse.model_validate(keyword) for keyword in keywords]

    async def get_keywords_by_niche(self, niche_id: uuid.UUID) -> list[KeywordResponse]:
        """Get keywords by niche ID."""
        keywords = await self.repository.get_by_niche_id(niche_id)
        return [KeywordResponse.model_validate(keyword) for keyword in keywords]

    async def get_keywords_by_subniche(
        self, subniche_id: uuid.UUID
    ) -> list[KeywordResponse]:
        """Get keywords by subniche ID."""
        keywords = await self.repository.get_by_subniche_id(subniche_id)
        return [KeywordResponse.model_validate(keyword) for keyword in keywords]

    async def get_favorite_keywords(self) -> list[KeywordResponse]:
        """Get favorite keywords."""
        keywords = await self.repository.get_favorites()
        return [KeywordResponse.model_validate(keyword) for keyword in keywords]

    async def update_keyword(
        self, keyword_id: uuid.UUID, keyword_data: KeywordUpdate, user_id: str
    ) -> KeywordResponse:
        """Update keyword by ID."""
        keyword = await self.repository.update(keyword_id, keyword_data, user_id)
        return KeywordResponse.model_validate(keyword)

    async def delete_keyword(self, keyword_id: uuid.UUID) -> None:
        """Delete keyword by ID."""
        await self.repository.delete(keyword_id)

    async def get_filtered_and_paginated_keywords(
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
        limit: int = 10,
    ) -> PaginatedKeywordResponse:
        """Get filtered and paginated keywords with related domain, niche, and subniche information."""
        keywords, total_items = (
            await self.repository.get_all_with_filters_and_pagination(
                user_id=user_id,
                is_leader=is_leader,
                domain_id=domain_id,
                niche_id=niche_id,
                sub_niche_id=sub_niche_id,
                project_staff_id=project_staff_id,
                status=status,
                status_run=status_run,
                favorite=favorite,
                created_at_month=created_at_month,
                created_at_year=created_at_year,
                search=search,
                page=page,
                limit=limit,
            )
        )
        # Convert to response models with relations
        keyword_responses = []
        for keyword in keywords:
            keyword_response = KeywordResponseWithRelations.model_validate(keyword)

            # Add domain information
            if keyword.domain:
                keyword_response.domain = keyword.domain

            # Add niche information
            if keyword.niche:
                keyword_response.niche = keyword.niche

            # Add subniche information - fetch subniches by IDs
            if keyword.list_sub_niche_id:
                from api.src.keywords.repository import SubnicheRepository

                subniche_repo = SubnicheRepository(self.repository.session)
                subniches = []
                for subniche_id in keyword.list_sub_niche_id:
                    try:
                        subniche = await subniche_repo.get_by_id(subniche_id)
                        subniches.append(subniche)
                    except:
                        # Skip if subniche not found
                        pass
                keyword_response.list_sub_niche = subniches

            keyword_responses.append(keyword_response)

        # Calculate pagination info
        total_pages = (total_items + limit - 1) // limit

        return PaginatedKeywordResponse(
            items=keyword_responses,
            total_items=total_items,
            page=page,
            limit=limit,
            total_pages=total_pages,
        )


# ===== Keyword History Search Service =====
class KeywordHistorySearchService:
    """Service layer for keyword history search operations."""

    def __init__(self, repository: KeywordHistorySearchRepository):
        self.repository = repository

    async def create_history_search(
        self, history_data: KeywordHistorySearchCreate
    ) -> KeywordHistorySearchResponse:
        """Create a new keyword history search."""
        history = await self.repository.create(history_data)
        return KeywordHistorySearchResponse.model_validate(history)

    async def get_history_search(
        self, history_id: uuid.UUID
    ) -> KeywordHistorySearchResponse:
        """Get keyword history search by ID."""
        history = await self.repository.get_by_id(history_id)
        return KeywordHistorySearchResponse.model_validate(history)

    async def get_all_history_searches(self) -> list[KeywordHistorySearchResponse]:
        """Get all keyword history searches."""
        histories = await self.repository.get_all()
        return [
            KeywordHistorySearchResponse.model_validate(history)
            for history in histories
        ]

    async def get_history_searches_by_keyword(
        self, keyword_id: uuid.UUID
    ) -> list[KeywordHistorySearchResponse]:
        """Get keyword history searches by keyword ID."""
        histories = await self.repository.get_by_keyword_id(keyword_id)
        return [
            KeywordHistorySearchResponse.model_validate(history)
            for history in histories
        ]

    async def update_history_search(
        self, history_id: uuid.UUID, history_data: KeywordHistorySearchUpdate
    ) -> KeywordHistorySearchResponse:
        """Update keyword history search by ID."""
        history = await self.repository.update(history_id, history_data)
        return KeywordHistorySearchResponse.model_validate(history)

    async def delete_history_search(self, history_id: uuid.UUID) -> None:
        """Delete keyword history search by ID."""
        await self.repository.delete(history_id)


# ===== Keyword History Service =====
class KeywordHistoryService:
    """Service layer for keyword history operations."""

    def __init__(self, repository: KeywordHistoryRepository):
        self.repository = repository

    async def create_history(
        self, history_data: KeywordHistoryCreate
    ) -> KeywordHistoryResponse:
        """Create a new keyword history."""
        history = await self.repository.create(history_data)
        return KeywordHistoryResponse.model_validate(history)

    async def get_history(self, history_id: uuid.UUID) -> KeywordHistoryResponse:
        """Get keyword history by ID."""
        history = await self.repository.get_by_id(history_id)
        return KeywordHistoryResponse.model_validate(history)

    async def get_all_histories(self) -> list[KeywordHistoryResponse]:
        """Get all keyword histories."""
        histories = await self.repository.get_all()
        return [KeywordHistoryResponse.model_validate(history) for history in histories]

    async def get_histories_by_keyword(
        self, keyword_id: uuid.UUID
    ) -> list[KeywordHistoryResponse]:
        """Get keyword histories by keyword ID."""
        histories = await self.repository.get_by_keyword_id(keyword_id)
        return [KeywordHistoryResponse.model_validate(history) for history in histories]

    async def update_history(
        self, history_id: uuid.UUID, history_data: KeywordHistoryUpdate
    ) -> KeywordHistoryResponse:
        """Update keyword history by ID."""
        history = await self.repository.update(history_id, history_data)
        return KeywordHistoryResponse.model_validate(history)

    async def delete_history(self, history_id: uuid.UUID) -> None:
        """Delete keyword history by ID."""
        await self.repository.delete(history_id)
