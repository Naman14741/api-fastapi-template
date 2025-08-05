import uuid

import pytest
from fastapi import status
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.main import app
from api.src.keywords.models import Domain, Keyword, Niche, Subniche, KeywordStatus

pytestmark = [
    pytest.mark.asyncio,
    pytest.mark.keywords,
]


@pytest.fixture
async def test_domain(session: AsyncSession) -> Domain:
    """Create a test domain for keyword tests."""
    domain = Domain(id=uuid.uuid4(), name="Test Domain for Keyword")
    session.add(domain)
    await session.commit()
    return domain


@pytest.fixture
async def test_niche(session: AsyncSession, test_domain: Domain) -> Niche:
    """Create a test niche for keyword tests."""
    niche = Niche(id=uuid.uuid4(), name="Test Niche for Keyword", domain_id=test_domain.id)
    session.add(niche)
    await session.commit()
    return niche


@pytest.fixture
async def test_subniche(session: AsyncSession, test_niche: Niche) -> Subniche:
    """Create a test subniche for keyword tests."""
    subniche = Subniche(id=uuid.uuid4(), name="Test Subniche for Keyword", niche_id=test_niche.id)
    session.add(subniche)
    await session.commit()
    return subniche


async def test_create_keyword_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test creating a keyword returns correct status code."""
    keyword_data = {
        "prefix": "test",
        "main_keyword": "keyword",
        "suffix": "example",
        "full_keyword": "test keyword example",
        "scan_platform": "google",
        "domain_id": str(test_domain.id),
        "niche_id": str(test_niche.id),
        "sub_niche_id": str(test_subniche.id),
    }
    
    response = await client.post(
        "/keywords/",
        headers=default_user_headers,
        json=keyword_data,
    )

    assert response.status_code == status.HTTP_201_CREATED


async def test_create_keyword_saved_in_db(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test created keyword is properly saved in database."""
    keyword_data = {
        "prefix": "test",
        "main_keyword": "keyword",
        "suffix": "example",
        "full_keyword": "test keyword example db",
        "scan_platform": "google",
        "domain_id": str(test_domain.id),
        "niche_id": str(test_niche.id),
        "sub_niche_id": str(test_subniche.id),
    }
    
    response = await client.post(
        "/keywords/",
        headers=default_user_headers,
        json=keyword_data,
    )

    created_keyword = await session.scalar(
        select(Keyword).where(Keyword.full_keyword == keyword_data["full_keyword"])
    )
    assert created_keyword is not None
    assert created_keyword.prefix == keyword_data["prefix"]
    assert created_keyword.main_keyword == keyword_data["main_keyword"]
    assert created_keyword.suffix == keyword_data["suffix"]
    assert created_keyword.scan_platform == keyword_data["scan_platform"]
    assert created_keyword.domain_id == test_domain.id
    assert created_keyword.niche_id == test_niche.id
    assert created_keyword.sub_niche_id == test_subniche.id


async def test_get_keyword_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test getting a keyword returns correct status code."""
    # Create test keyword first
    keyword = Keyword(
        id=uuid.uuid4(),
        prefix="test",
        main_keyword="keyword",
        suffix="example",
        full_keyword="test keyword example get",
        scan_platform="google",
        domain_id=test_domain.id,
        niche_id=test_niche.id,
        sub_niche_id=test_subniche.id,
    )
    session.add(keyword)
    await session.commit()

    response = await client.get(
        f"/keywords/{keyword.id}",
        headers=default_user_headers,
    )

    assert response.status_code == status.HTTP_200_OK


async def test_get_keyword_data(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test getting a keyword returns correct data."""
    # Create test keyword first
    keyword = Keyword(
        id=uuid.uuid4(),
        prefix="test",
        main_keyword="keyword",
        suffix="example",
        full_keyword="test keyword example get data",
        scan_platform="google",
        domain_id=test_domain.id,
        niche_id=test_niche.id,
        sub_niche_id=test_subniche.id,
    )
    session.add(keyword)
    await session.commit()

    response = await client.get(
        f"/keywords/{keyword.id}",
        headers=default_user_headers,
    )

    keyword_data = response.json()
    assert keyword_data["prefix"] == keyword.prefix
    assert keyword_data["main_keyword"] == keyword.main_keyword
    assert keyword_data["suffix"] == keyword.suffix
    assert keyword_data["full_keyword"] == keyword.full_keyword
    assert keyword_data["scan_platform"] == keyword.scan_platform
    assert keyword_data["domain_id"] == str(test_domain.id)
    assert keyword_data["niche_id"] == str(test_niche.id)
    assert keyword_data["sub_niche_id"] == str(test_subniche.id)


async def test_get_keywords_by_domain_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
) -> None:
    """Test getting keywords by domain returns correct status code."""
    response = await client.get(
        f"/keywords/domains/{test_domain.id}/keywords/",
        headers=default_user_headers,
    )

    assert response.status_code == status.HTTP_200_OK


async def test_get_keywords_by_domain_data(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test getting keywords by domain returns correct data."""
    # Create test keywords first
    keywords = [
        Keyword(
            id=uuid.uuid4(),
            prefix=f"test{i}",
            main_keyword="keyword",
            suffix=f"example{i}",
            full_keyword=f"test{i} keyword example{i} domain",
            scan_platform="google",
            domain_id=test_domain.id,
            niche_id=test_niche.id,
            sub_niche_id=test_subniche.id,
        )
        for i in range(3)
    ]
    for keyword in keywords:
        session.add(keyword)
    await session.commit()

    response = await client.get(
        f"/keywords/domains/{test_domain.id}/keywords/",
        headers=default_user_headers,
    )

    keywords_data = response.json()
    assert len(keywords_data) >= 3  # There might be other keywords from other tests
    assert all(isinstance(k["id"], str) for k in keywords_data)
    assert all(isinstance(k["full_keyword"], str) for k in keywords_data)
    assert all(k["domain_id"] == str(test_domain.id) for k in keywords_data)
    # Verify our test keywords are in the list
    keyword_full_names = [k["full_keyword"] for k in keywords_data]
    assert all(k.full_keyword in keyword_full_names for k in keywords)


async def test_get_keywords_by_niche_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test getting keywords by niche returns correct status code."""
    response = await client.get(
        f"/keywords/niches/{test_niche.id}/keywords/",
        headers=default_user_headers,
    )

    assert response.status_code == status.HTTP_200_OK


async def test_get_keywords_by_niche_data(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test getting keywords by niche returns correct data."""
    # Create test keywords first
    keywords = [
        Keyword(
            id=uuid.uuid4(),
            prefix=f"test{i}",
            main_keyword="keyword",
            suffix=f"example{i}",
            full_keyword=f"test{i} keyword example{i} niche",
            scan_platform="google",
            domain_id=test_domain.id,
            niche_id=test_niche.id,
            sub_niche_id=test_subniche.id,
        )
        for i in range(3)
    ]
    for keyword in keywords:
        session.add(keyword)
    await session.commit()

    response = await client.get(
        f"/keywords/niches/{test_niche.id}/keywords/",
        headers=default_user_headers,
    )

    keywords_data = response.json()
    assert len(keywords_data) >= 3  # There might be other keywords from other tests
    assert all(isinstance(k["id"], str) for k in keywords_data)
    assert all(isinstance(k["full_keyword"], str) for k in keywords_data)
    assert all(k["niche_id"] == str(test_niche.id) for k in keywords_data)
    # Verify our test keywords are in the list
    keyword_full_names = [k["full_keyword"] for k in keywords_data]
    assert all(k.full_keyword in keyword_full_names for k in keywords)


async def test_get_keywords_by_subniche_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_subniche: Subniche,
) -> None:
    """Test getting keywords by subniche returns correct status code."""
    response = await client.get(
        f"/keywords/subniches/{test_subniche.id}/keywords/",
        headers=default_user_headers,
    )

    assert response.status_code == status.HTTP_200_OK


async def test_get_keywords_by_subniche_data(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test getting keywords by subniche returns correct data."""
    # Create test keywords first
    keywords = [
        Keyword(
            id=uuid.uuid4(),
            prefix=f"test{i}",
            main_keyword="keyword",
            suffix=f"example{i}",
            full_keyword=f"test{i} keyword example{i} subniche",
            scan_platform="google",
            domain_id=test_domain.id,
            niche_id=test_niche.id,
            sub_niche_id=test_subniche.id,
        )
        for i in range(3)
    ]
    for keyword in keywords:
        session.add(keyword)
    await session.commit()

    response = await client.get(
        f"/keywords/subniches/{test_subniche.id}/keywords/",
        headers=default_user_headers,
    )

    keywords_data = response.json()
    assert len(keywords_data) >= 3  # There might be other keywords from other tests
    assert all(isinstance(k["id"], str) for k in keywords_data)
    assert all(isinstance(k["full_keyword"], str) for k in keywords_data)
    assert all(k["sub_niche_id"] == str(test_subniche.id) for k in keywords_data)
    # Verify our test keywords are in the list
    keyword_full_names = [k["full_keyword"] for k in keywords_data]
    assert all(k.full_keyword in keyword_full_names for k in keywords)


async def test_get_favorite_keywords_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
) -> None:
    """Test getting favorite keywords returns correct status code."""
    response = await client.get(
        "/keywords/favorites/",
        headers=default_user_headers,
    )

    assert response.status_code == status.HTTP_200_OK


async def test_get_favorite_keywords_data(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test getting favorite keywords returns correct data."""
    # Create test keywords first
    keywords = [
        Keyword(
            id=uuid.uuid4(),
            prefix=f"test{i}",
            main_keyword="keyword",
            suffix=f"example{i}",
            full_keyword=f"test{i} keyword example{i} favorite",
            scan_platform="google",
            domain_id=test_domain.id,
            niche_id=test_niche.id,
            sub_niche_id=test_subniche.id,
            favorite=True,
        )
        for i in range(3)
    ]
    for keyword in keywords:
        session.add(keyword)
    await session.commit()

    response = await client.get(
        "/keywords/favorites/",
        headers=default_user_headers,
    )

    keywords_data = response.json()
    assert len(keywords_data) >= 3  # There might be other keywords from other tests
    assert all(isinstance(k["id"], str) for k in keywords_data)
    assert all(isinstance(k["full_keyword"], str) for k in keywords_data)
    assert all(k["favorite"] is True for k in keywords_data)
    # Verify our test keywords are in the list
    keyword_full_names = [k["full_keyword"] for k in keywords_data]
    assert all(k.full_keyword in keyword_full_names for k in keywords)


async def test_update_keyword_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test updating a keyword returns correct status code."""
    # Create test keyword first
    keyword = Keyword(
        id=uuid.uuid4(),
        prefix="test",
        main_keyword="keyword",
        suffix="example",
        full_keyword="test keyword example update",
        scan_platform="google",
        domain_id=test_domain.id,
        niche_id=test_niche.id,
        sub_niche_id=test_subniche.id,
    )
    session.add(keyword)
    await session.commit()

    update_data = {
        "prefix": "updated",
        "main_keyword": "keyword",
        "suffix": "test",
        "full_keyword": "updated keyword test",
        "scan_platform": "bing",
    }

    response = await client.patch(
        f"/keywords/{keyword.id}",
        headers=default_user_headers,
        json=update_data,
    )

    assert response.status_code == status.HTTP_200_OK


async def test_update_keyword_in_db(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test keyword is properly updated in database."""
    # Create test keyword first
    keyword = Keyword(
        id=uuid.uuid4(),
        prefix="test",
        main_keyword="keyword",
        suffix="example",
        full_keyword="test keyword example update db",
        scan_platform="google",
        domain_id=test_domain.id,
        niche_id=test_niche.id,
        sub_niche_id=test_subniche.id,
    )
    session.add(keyword)
    await session.commit()

    update_data = {
        "prefix": "updated",
        "main_keyword": "keyword",
        "suffix": "test",
        "full_keyword": "updated keyword test db",
        "scan_platform": "bing",
    }

    await client.patch(
        f"/keywords/{keyword.id}",
        headers=default_user_headers,
        json=update_data,
    )

    updated_keyword = await session.get(Keyword, keyword.id)
    assert updated_keyword is not None
    assert updated_keyword.prefix == update_data["prefix"]
    assert updated_keyword.main_keyword == update_data["main_keyword"]
    assert updated_keyword.suffix == update_data["suffix"]
    assert updated_keyword.full_keyword == update_data["full_keyword"]
    assert updated_keyword.scan_platform == update_data["scan_platform"]


async def test_delete_keyword_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test deleting a keyword returns correct status code."""
    # Create test keyword first
    keyword = Keyword(
        id=uuid.uuid4(),
        prefix="test",
        main_keyword="keyword",
        suffix="example",
        full_keyword="test keyword example delete",
        scan_platform="google",
        domain_id=test_domain.id,
        niche_id=test_niche.id,
        sub_niche_id=test_subniche.id,
    )
    session.add(keyword)
    await session.commit()

    response = await client.delete(
        f"/keywords/{keyword.id}",
        headers=default_user_headers,
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_delete_keyword_from_db(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test keyword is properly deleted from database."""
    # Create test keyword first
    keyword = Keyword(
        id=uuid.uuid4(),
        prefix="test",
        main_keyword="keyword",
        suffix="example",
        full_keyword="test keyword example delete db",
        scan_platform="google",
        domain_id=test_domain.id,
        niche_id=test_niche.id,
        sub_niche_id=test_subniche.id,
    )
    session.add(keyword)
    await session.commit()

    await client.delete(
        f"/keywords/{keyword.id}",
        headers=default_user_headers,
    )

    deleted_keyword = await session.get(Keyword, keyword.id)
    assert deleted_keyword is None


async def test_list_keywords_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
) -> None:
    """Test listing keywords returns correct status code."""
    response = await client.get(
        "/keywords/",
        headers=default_user_headers,
    )

    assert response.status_code == status.HTTP_200_OK


async def test_list_keywords_data(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_domain: Domain,
    test_niche: Niche,
    test_subniche: Subniche,
) -> None:
    """Test listing keywords returns correct data."""
    # Create test keywords first
    keywords = [
        Keyword(
            id=uuid.uuid4(),
            prefix=f"test{i}",
            main_keyword="keyword",
            suffix=f"example{i}",
            full_keyword=f"test{i} keyword example{i}",
            scan_platform="google",
            domain_id=test_domain.id,
            niche_id=test_niche.id,
            sub_niche_id=test_subniche.id,
        )
        for i in range(3)
    ]
    for keyword in keywords:
        session.add(keyword)
    await session.commit()

    response = await client.get(
        "/keywords/",
        headers=default_user_headers,
    )

    keywords_data = response.json()
    assert len(keywords_data) >= 3  # There might be other keywords from other tests
    assert all(isinstance(k["id"], str) for k in keywords_data)
    assert all(isinstance(k["full_keyword"], str) for k in keywords_data)
    # Verify our test keywords are in the list
    keyword_full_names = [k["full_keyword"] for k in keywords_data]
    assert all(k.full_keyword in keyword_full_names for k in keywords) 