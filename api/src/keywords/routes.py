import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.database import get_session
from api.core.logging import get_logger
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
    KeywordUpdate,
    NicheCreate,
    NicheResponse,
    NicheUpdate,
    PaginatedKeywordResponse,
    SubnicheCreate,
    SubnicheResponse,
    SubnicheUpdate,
)
from api.src.keywords.service import (
    DomainService,
    KeywordHistorySearchService,
    KeywordHistoryService,
    KeywordService,
    NicheService,
    SubnicheService,
)

# Set up logger for this module
logger = get_logger(__name__)

router = APIRouter(prefix="/keywords")


# ===== Domain Dependencies =====
def get_domain_service(session: AsyncSession = Depends(get_session)) -> DomainService:
    """Dependency for getting domain service instance."""
    repository = DomainRepository(session)
    return DomainService(repository)


# ===== Niche Dependencies =====
def get_niche_service(session: AsyncSession = Depends(get_session)) -> NicheService:
    """Dependency for getting niche service instance."""
    repository = NicheRepository(session)
    return NicheService(repository)


# ===== Subniche Dependencies =====
def get_subniche_service(
    session: AsyncSession = Depends(get_session),
) -> SubnicheService:
    """Dependency for getting subniche service instance."""
    repository = SubnicheRepository(session)
    return SubnicheService(repository)


# ===== Keyword Dependencies =====
def get_keyword_service(session: AsyncSession = Depends(get_session)) -> KeywordService:
    """Dependency for getting keyword service instance."""
    repository = KeywordRepository(session)
    return KeywordService(repository)


# ===== Keyword History Search Dependencies =====
def get_keyword_history_search_service(
    session: AsyncSession = Depends(get_session),
) -> KeywordHistorySearchService:
    """Dependency for getting keyword history search service instance."""
    repository = KeywordHistorySearchRepository(session)
    return KeywordHistorySearchService(repository)


# ===== Keyword History Dependencies =====
def get_keyword_history_service(
    session: AsyncSession = Depends(get_session),
) -> KeywordHistoryService:
    """Dependency for getting keyword history service instance."""
    repository = KeywordHistoryRepository(session)
    return KeywordHistoryService(repository)


# ===== Domain Routes =====
@router.get("/domains", response_model=list[DomainResponse], tags=["domains"])
async def get_all_domains(
    service: DomainService = Depends(get_domain_service),
) -> list[DomainResponse]:
    """Get all domains."""
    logger.debug("Fetching all domains")
    try:
        domains = await service.get_all_domains()
        logger.info(f"Retrieved {len(domains)} domains")
        return domains
    except Exception as e:
        logger.error(f"Failed to fetch domains: {str(e)}")
        raise


@router.get("/domains/{domain_id}", response_model=DomainResponse, tags=["domains"])
async def get_domain(
    domain_id: uuid.UUID,
    service: DomainService = Depends(get_domain_service),
) -> DomainResponse:
    """Get domain by ID."""
    logger.debug(f"Fetching domain {domain_id}")
    try:
        domain = await service.get_domain(domain_id)
        logger.info(f"Retrieved domain {domain_id}")
        return domain
    except Exception as e:
        logger.error(f"Failed to fetch domain {domain_id}: {str(e)}")
        raise


@router.post(
    "/domains",
    response_model=DomainResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["domains"],
)
async def create_domain(
    domain_data: DomainCreate,
    request: Request,
    service: DomainService = Depends(get_domain_service),
) -> DomainResponse:
    """Create a new domain."""
    logger.debug("Creating new domain")
    try:
        domain = await service.create_domain(domain_data, request.state.user_id)
        logger.info(f"Created domain {domain.id}")
        return domain
    except Exception as e:
        logger.error(f"Failed to create domain: {str(e)}")
        raise


@router.patch("/domains/{domain_id}", response_model=DomainResponse, tags=["domains"])
async def update_domain(
    domain_id: uuid.UUID,
    domain_data: DomainUpdate,
    request: Request,
    service: DomainService = Depends(get_domain_service),
) -> DomainResponse:
    """Update domain by ID."""
    logger.debug(f"Updating domain {domain_id}")
    try:
        domain = await service.update_domain(
            domain_id, domain_data, request.state.user_id
        )
        logger.info(f"Updated domain {domain_id}")
        return domain
    except Exception as e:
        logger.error(f"Failed to update domain {domain_id}: {str(e)}")
        raise


@router.delete(
    "/domains/{domain_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["domains"]
)
async def delete_domain(
    domain_id: uuid.UUID,
    service: DomainService = Depends(get_domain_service),
) -> None:
    """Delete domain by ID."""
    logger.debug(f"Deleting domain {domain_id}")
    try:
        await service.delete_domain(domain_id)
        logger.info(f"Deleted domain {domain_id}")
    except Exception as e:
        logger.error(f"Failed to delete domain {domain_id}: {str(e)}")
        raise


# ===== Niche Routes =====
# @router.get("/niches", response_model=list[NicheResponse], tags=["niches"])
# async def get_all_niches(
#     service: NicheService = Depends(get_niche_service),

# ) -> list[NicheResponse]:
#     """Get all niches."""
#     logger.debug("Fetching all niches")
#     try:
#         niches = await service.get_all_niches()
#         logger.info(f"Retrieved {len(niches)} niches")
#         return niches
#     except Exception as e:
#         logger.error(f"Failed to fetch niches: {str(e)}")
#         raise


@router.get("/niches/{niche_id}", response_model=NicheResponse, tags=["niches"])
async def get_niche(
    niche_id: uuid.UUID,
    service: NicheService = Depends(get_niche_service),
) -> NicheResponse:
    """Get niche by ID."""
    logger.debug(f"Fetching niche {niche_id}")
    try:
        niche = await service.get_niche(niche_id)
        logger.info(f"Retrieved niche {niche_id}")
        return niche
    except Exception as e:
        logger.error(f"Failed to fetch niche {niche_id}: {str(e)}")
        raise


@router.get(
    "/domains/{domain_id}/niches", response_model=list[NicheResponse], tags=["niches"]
)
async def get_niches_by_domain(
    domain_id: uuid.UUID,
    service: NicheService = Depends(get_niche_service),
) -> list[NicheResponse]:
    """Get niches by domain ID."""
    logger.debug(f"Fetching niches for domain {domain_id}")
    try:
        niches = await service.get_niches_by_domain(domain_id)
        logger.info(f"Retrieved {len(niches)} niches for domain {domain_id}")
        return niches
    except Exception as e:
        logger.error(f"Failed to fetch niches for domain {domain_id}: {str(e)}")
        raise


@router.post(
    "/niches",
    response_model=NicheResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["niches"],
)
async def create_niche(
    niche_data: NicheCreate,
    request: Request,
    service: NicheService = Depends(get_niche_service),
) -> NicheResponse:
    """Create a new niche."""
    logger.debug("Creating new niche")
    try:
        niche = await service.create_niche(niche_data, request.state.user_id)
        logger.info(f"Created niche {niche.id}")
        return niche
    except Exception as e:
        logger.error(f"Failed to create niche: {str(e)}")
        raise


@router.patch("/niches/{niche_id}", response_model=NicheResponse, tags=["niches"])
async def update_niche(
    niche_id: uuid.UUID,
    niche_data: NicheUpdate,
    request: Request,
    service: NicheService = Depends(get_niche_service),
) -> NicheResponse:
    """Update niche by ID."""
    logger.debug(f"Updating niche {niche_id}")
    try:
        niche = await service.update_niche(niche_id, niche_data, request.state.user_id)
        logger.info(f"Updated niche {niche_id}")
        return niche
    except Exception as e:
        logger.error(f"Failed to update niche {niche_id}: {str(e)}")
        raise


@router.delete(
    "/niches/{niche_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["niches"]
)
async def delete_niche(
    niche_id: uuid.UUID,
    service: NicheService = Depends(get_niche_service),
) -> None:
    """Delete niche by ID."""
    logger.debug(f"Deleting niche {niche_id}")
    try:
        await service.delete_niche(niche_id)
        logger.info(f"Deleted niche {niche_id}")
    except Exception as e:
        logger.error(f"Failed to delete niche {niche_id}: {str(e)}")
        raise


# ===== Subniche Routes =====
# @router.get("/subniches", response_model=list[SubnicheResponse], tags=["subniches"])
# async def get_all_subniches(
#     service: SubnicheService = Depends(get_subniche_service),

# ) -> list[SubnicheResponse]:
#     """Get all subniches."""
#     logger.debug("Fetching all subniches")
#     try:
#         subniches = await service.get_all_subniches()
#         logger.info(f"Retrieved {len(subniches)} subniches")
#         return subniches
#     except Exception as e:
#         logger.error(f"Failed to fetch subniches: {str(e)}")
#         raise


@router.get(
    "/subniches/{subniche_id}", response_model=SubnicheResponse, tags=["subniches"]
)
async def get_subniche(
    subniche_id: uuid.UUID,
    service: SubnicheService = Depends(get_subniche_service),
) -> SubnicheResponse:
    """Get subniche by ID."""
    logger.debug(f"Fetching subniche {subniche_id}")
    try:
        subniche = await service.get_subniche(subniche_id)
        logger.info(f"Retrieved subniche {subniche_id}")
        return subniche
    except Exception as e:
        logger.error(f"Failed to fetch subniche {subniche_id}: {str(e)}")
        raise


@router.get(
    "/niches/{niche_id}/subniches",
    response_model=list[SubnicheResponse],
    tags=["subniches"],
)
async def get_subniches_by_niche(
    niche_id: uuid.UUID,
    service: SubnicheService = Depends(get_subniche_service),
) -> list[SubnicheResponse]:
    """Get subniches by niche ID."""
    logger.debug(f"Fetching subniches for niche {niche_id}")
    try:
        subniches = await service.get_subniches_by_niche(niche_id)
        logger.info(f"Retrieved {len(subniches)} subniches for niche {niche_id}")
        return subniches
    except Exception as e:
        logger.error(f"Failed to fetch subniches for niche {niche_id}: {str(e)}")
        raise


@router.post(
    "/subniches",
    response_model=SubnicheResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["subniches"],
)
async def create_subniche(
    subniche_data: SubnicheCreate,
    request: Request,
    service: SubnicheService = Depends(get_subniche_service),
) -> SubnicheResponse:
    """Create a new subniche."""
    logger.debug("Creating new subniche")
    try:
        subniche = await service.create_subniche(subniche_data, request.state.user_id)
        logger.info(f"Created subniche {subniche.id}")
        return subniche
    except Exception as e:
        logger.error(f"Failed to create subniche: {str(e)}")
        raise


@router.patch(
    "/subniches/{subniche_id}", response_model=SubnicheResponse, tags=["subniches"]
)
async def update_subniche(
    subniche_id: uuid.UUID,
    subniche_data: SubnicheUpdate,
    request: Request,
    service: SubnicheService = Depends(get_subniche_service),
) -> SubnicheResponse:
    """Update subniche by ID."""
    logger.debug(f"Updating subniche {subniche_id}")
    try:
        subniche = await service.update_subniche(
            subniche_id, subniche_data, request.state.user_id
        )
        logger.info(f"Updated subniche {subniche_id}")
        return subniche
    except Exception as e:
        logger.error(f"Failed to update subniche {subniche_id}: {str(e)}")
        raise


@router.delete(
    "/subniches/{subniche_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["subniches"],
)
async def delete_subniche(
    subniche_id: uuid.UUID,
    service: SubnicheService = Depends(get_subniche_service),
) -> None:
    """Delete subniche by ID."""
    logger.debug(f"Deleting subniche {subniche_id}")
    try:
        await service.delete_subniche(subniche_id)
        logger.info(f"Deleted subniche {subniche_id}")
    except Exception as e:
        logger.error(f"Failed to delete subniche {subniche_id}: {str(e)}")
        raise


# ===== Keyword Routes =====
@router.get("", response_model=PaginatedKeywordResponse, tags=["keywords"])
async def get_all_keywords(
    request: Request,
    domain_id: Optional[uuid.UUID] = None,
    niche_id: Optional[uuid.UUID] = None,
    sub_niche_id: Optional[uuid.UUID] = None,
    project_staff_id: Optional[uuid.UUID] = None,
    status: Optional[str] = "active",
    status_run: Optional[str] = None,
    favorite: Optional[bool] = None,
    created_at_month: Optional[int] = None,
    created_at_year: Optional[int] = None,
    search: Optional[str] = None,
    page: int = 1,
    limit: int = 10,
    service: KeywordService = Depends(get_keyword_service),
) -> PaginatedKeywordResponse:
    """Get all keywords with filtering and pagination."""
    logger.debug("Fetching keywords with filters and pagination")
    try:
        is_leader = (
            "leader" in request.state.user_role.lower()
            or "admin" in request.state.user_role.lower()
        )
        result = await service.get_filtered_and_paginated_keywords(
            user_id=request.state.user_id,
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
        logger.info(
            f"Retrieved {len(result.items)} keywords out of {result.total_items} total"
        )
        return result
    except Exception as e:
        logger.error(f"Failed to fetch keywords: {str(e)}")
        raise


@router.get("/{keyword_id}", response_model=KeywordResponse, tags=["keywords"])
async def get_keyword(
    keyword_id: uuid.UUID,
    service: KeywordService = Depends(get_keyword_service),
) -> KeywordResponse:
    """Get keyword by ID."""
    logger.debug(f"Fetching keyword {keyword_id}")
    try:
        keyword = await service.get_keyword(keyword_id)
        logger.info(f"Retrieved keyword {keyword_id}")
        return keyword
    except Exception as e:
        logger.error(f"Failed to fetch keyword {keyword_id}: {str(e)}")
        raise


@router.get(
    "/domains/{domain_id}/keywords",
    response_model=list[KeywordResponse],
    tags=["keywords"],
)
async def get_keywords_by_domain(
    domain_id: uuid.UUID,
    service: KeywordService = Depends(get_keyword_service),
) -> list[KeywordResponse]:
    """Get keywords by domain ID."""
    logger.debug(f"Fetching keywords for domain {domain_id}")
    try:
        keywords = await service.get_keywords_by_domain(domain_id)
        logger.info(f"Retrieved {len(keywords)} keywords for domain {domain_id}")
        return keywords
    except Exception as e:
        logger.error(f"Failed to fetch keywords for domain {domain_id}: {str(e)}")
        raise


@router.get(
    "/niches/{niche_id}/keywords",
    response_model=list[KeywordResponse],
    tags=["keywords"],
)
async def get_keywords_by_niche(
    niche_id: uuid.UUID,
    service: KeywordService = Depends(get_keyword_service),
) -> list[KeywordResponse]:
    """Get keywords by niche ID."""
    logger.debug(f"Fetching keywords for niche {niche_id}")
    try:
        keywords = await service.get_keywords_by_niche(niche_id)
        logger.info(f"Retrieved {len(keywords)} keywords for niche {niche_id}")
        return keywords
    except Exception as e:
        logger.error(f"Failed to fetch keywords for niche {niche_id}: {str(e)}")
        raise


@router.get(
    "/subniches/{subniche_id}/keywords",
    response_model=list[KeywordResponse],
    tags=["keywords"],
)
async def get_keywords_by_subniche(
    subniche_id: uuid.UUID,
    service: KeywordService = Depends(get_keyword_service),
) -> list[KeywordResponse]:
    """Get keywords by subniche ID."""
    logger.debug(f"Fetching keywords for subniche {subniche_id}")
    try:
        keywords = await service.get_keywords_by_subniche(subniche_id)
        logger.info(f"Retrieved {len(keywords)} keywords for subniche {subniche_id}")
        return keywords
    except Exception as e:
        logger.error(f"Failed to fetch keywords for subniche {subniche_id}: {str(e)}")
        raise


@router.get("/favorites", response_model=list[KeywordResponse], tags=["keywords"])
async def get_favorite_keywords(
    service: KeywordService = Depends(get_keyword_service),
) -> list[KeywordResponse]:
    """Get favorite keywords."""
    logger.debug("Fetching favorite keywords")
    try:
        keywords = await service.get_favorite_keywords()
        logger.info(f"Retrieved {len(keywords)} favorite keywords")
        return keywords
    except Exception as e:
        logger.error(f"Failed to fetch favorite keywords: {str(e)}")
        raise


@router.post(
    "",
    response_model=KeywordResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["keywords"],
)
async def create_keyword(
    keyword_data: KeywordCreate,
    request: Request,
    service: KeywordService = Depends(get_keyword_service),
) -> KeywordResponse:
    """Create a new keyword."""
    logger.debug("Creating new keyword")
    try:
        keyword = await service.create_keyword(keyword_data, request.state.user_id)
        logger.info(f"Created keyword {keyword.id}")
        return keyword
    except Exception as e:
        logger.error(f"Failed to create keyword: {str(e)}")
        raise


@router.patch("/{keyword_id}", response_model=KeywordResponse, tags=["keywords"])
async def update_keyword(
    keyword_id: uuid.UUID,
    keyword_data: KeywordUpdate,
    request: Request,
    service: KeywordService = Depends(get_keyword_service),
) -> KeywordResponse:
    """Update keyword by ID."""
    logger.debug(f"Updating keyword {keyword_id}")
    try:
        keyword = await service.update_keyword(
            keyword_id, keyword_data, request.state.user_id
        )
        logger.info(f"Updated keyword {keyword_id}")
        return keyword
    except Exception as e:
        logger.error(f"Failed to update keyword {keyword_id}: {str(e)}")
        raise


@router.delete(
    "/{keyword_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["keywords"]
)
async def delete_keyword(
    keyword_id: uuid.UUID,
    service: KeywordService = Depends(get_keyword_service),
) -> None:
    """Delete keyword by ID."""
    logger.debug(f"Deleting keyword {keyword_id}")
    try:
        await service.delete_keyword(keyword_id)
        logger.info(f"Deleted keyword {keyword_id}")
    except Exception as e:
        logger.error(f"Failed to delete keyword {keyword_id}: {str(e)}")
        raise


# ===== Keyword History Search Routes =====
@router.get(
    "/history-searches",
    response_model=list[KeywordHistorySearchResponse],
    tags=["keyword-history-search"],
)
async def get_all_history_searches(
    service: KeywordHistorySearchService = Depends(get_keyword_history_search_service),
) -> list[KeywordHistorySearchResponse]:
    """Get all keyword history searches."""
    logger.debug("Fetching all keyword history searches")
    try:
        histories = await service.get_all_history_searches()
        logger.info(f"Retrieved {len(histories)} keyword history searches")
        return histories
    except Exception as e:
        logger.error(f"Failed to fetch keyword history searches: {str(e)}")
        raise


@router.get(
    "/history-searches/{history_id}",
    response_model=KeywordHistorySearchResponse,
    tags=["keyword-history-search"],
)
async def get_history_search(
    history_id: uuid.UUID,
    service: KeywordHistorySearchService = Depends(get_keyword_history_search_service),
) -> KeywordHistorySearchResponse:
    """Get keyword history search by ID."""
    logger.debug(f"Fetching keyword history search {history_id}")
    try:
        history = await service.get_history_search(history_id)
        logger.info(f"Retrieved keyword history search {history_id}")
        return history
    except Exception as e:
        logger.error(f"Failed to fetch keyword history search {history_id}: {str(e)}")
        raise


@router.get(
    "/{keyword_id}/history-searches",
    response_model=list[KeywordHistorySearchResponse],
    tags=["keyword-history-search"],
)
async def get_history_searches_by_keyword(
    keyword_id: uuid.UUID,
    service: KeywordHistorySearchService = Depends(get_keyword_history_search_service),
) -> list[KeywordHistorySearchResponse]:
    """Get keyword history searches by keyword ID."""
    logger.debug(f"Fetching keyword history searches for keyword {keyword_id}")
    try:
        histories = await service.get_history_searches_by_keyword(keyword_id)
        logger.info(
            f"Retrieved {len(histories)} keyword history searches for keyword {keyword_id}"
        )
        return histories
    except Exception as e:
        logger.error(
            f"Failed to fetch keyword history searches for keyword {keyword_id}: {str(e)}"
        )
        raise


@router.post(
    "/history-searches",
    response_model=KeywordHistorySearchResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["keyword-history-search"],
)
async def create_history_search(
    history_data: KeywordHistorySearchCreate,
    service: KeywordHistorySearchService = Depends(get_keyword_history_search_service),
) -> KeywordHistorySearchResponse:
    """Create a new keyword history search."""
    logger.debug("Creating new keyword history search")
    try:
        history = await service.create_history_search(history_data)
        logger.info(f"Created keyword history search {history.id}")
        return history
    except Exception as e:
        logger.error(f"Failed to create keyword history search: {str(e)}")
        raise


@router.patch(
    "/history-searches/{history_id}",
    response_model=KeywordHistorySearchResponse,
    tags=["keyword-history-search"],
)
async def update_history_search(
    history_id: uuid.UUID,
    history_data: KeywordHistorySearchUpdate,
    service: KeywordHistorySearchService = Depends(get_keyword_history_search_service),
) -> KeywordHistorySearchResponse:
    """Update keyword history search by ID."""
    logger.debug(f"Updating keyword history search {history_id}")
    try:
        history = await service.update_history_search(history_id, history_data)
        logger.info(f"Updated keyword history search {history_id}")
        return history
    except Exception as e:
        logger.error(f"Failed to update keyword history search {history_id}: {str(e)}")
        raise


@router.delete(
    "/history-searches/{history_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["keyword-history-search"],
)
async def delete_history_search(
    history_id: uuid.UUID,
    service: KeywordHistorySearchService = Depends(get_keyword_history_search_service),
) -> None:
    """Delete keyword history search by ID."""
    logger.debug(f"Deleting keyword history search {history_id}")
    try:
        await service.delete_history_search(history_id)
        logger.info(f"Deleted keyword history search {history_id}")
    except Exception as e:
        logger.error(f"Failed to delete keyword history search {history_id}: {str(e)}")
        raise


# ===== Keyword History Routes =====
@router.get(
    "/histories", response_model=list[KeywordHistoryResponse], tags=["keyword-history"]
)
async def get_all_histories(
    service: KeywordHistoryService = Depends(get_keyword_history_service),
) -> list[KeywordHistoryResponse]:
    """Get all keyword histories."""
    logger.debug("Fetching all keyword histories")
    try:
        histories = await service.get_all_histories()
        logger.info(f"Retrieved {len(histories)} keyword histories")
        return histories
    except Exception as e:
        logger.error(f"Failed to fetch keyword histories: {str(e)}")
        raise


@router.get(
    "/histories/{history_id}",
    response_model=KeywordHistoryResponse,
    tags=["keyword-history"],
)
async def get_history(
    history_id: uuid.UUID,
    service: KeywordHistoryService = Depends(get_keyword_history_service),
) -> KeywordHistoryResponse:
    """Get keyword history by ID."""
    logger.debug(f"Fetching keyword history {history_id}")
    try:
        history = await service.get_history(history_id)
        logger.info(f"Retrieved keyword history {history_id}")
        return history
    except Exception as e:
        logger.error(f"Failed to fetch keyword history {history_id}: {str(e)}")
        raise


@router.get(
    "/{keyword_id}/histories",
    response_model=list[KeywordHistoryResponse],
    tags=["keyword-history"],
)
async def get_histories_by_keyword(
    keyword_id: uuid.UUID,
    service: KeywordHistoryService = Depends(get_keyword_history_service),
) -> list[KeywordHistoryResponse]:
    """Get keyword histories by keyword ID."""
    logger.debug(f"Fetching keyword histories for keyword {keyword_id}")
    try:
        histories = await service.get_histories_by_keyword(keyword_id)
        logger.info(
            f"Retrieved {len(histories)} keyword histories for keyword {keyword_id}"
        )
        return histories
    except Exception as e:
        logger.error(
            f"Failed to fetch keyword histories for keyword {keyword_id}: {str(e)}"
        )
        raise


@router.post(
    "/histories",
    response_model=KeywordHistoryResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["keyword-history"],
)
async def create_history(
    history_data: KeywordHistoryCreate,
    service: KeywordHistoryService = Depends(get_keyword_history_service),
) -> KeywordHistoryResponse:
    """Create a new keyword history."""
    logger.debug("Creating new keyword history")
    try:
        history = await service.create_history(history_data)
        logger.info(f"Created keyword history {history.id}")
        return history
    except Exception as e:
        logger.error(f"Failed to create keyword history: {str(e)}")
        raise


@router.patch(
    "/histories/{history_id}",
    response_model=KeywordHistoryResponse,
    tags=["keyword-history"],
)
async def update_history(
    history_id: uuid.UUID,
    history_data: KeywordHistoryUpdate,
    service: KeywordHistoryService = Depends(get_keyword_history_service),
) -> KeywordHistoryResponse:
    """Update keyword history by ID."""
    logger.debug(f"Updating keyword history {history_id}")
    try:
        history = await service.update_history(history_id, history_data)
        logger.info(f"Updated keyword history {history_id}")
        return history
    except Exception as e:
        logger.error(f"Failed to update keyword history {history_id}: {str(e)}")
        raise


@router.delete(
    "/histories/{history_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["keyword-history"],
)
async def delete_history(
    history_id: uuid.UUID,
    service: KeywordHistoryService = Depends(get_keyword_history_service),
) -> None:
    """Delete keyword history by ID."""
    logger.debug(f"Deleting keyword history {history_id}")
    try:
        await service.delete_history(history_id)
        logger.info(f"Deleted keyword history {history_id}")
    except Exception as e:
        logger.error(f"Failed to delete keyword history {history_id}: {str(e)}")
        raise
