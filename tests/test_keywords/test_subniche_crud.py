import uuid

import pytest
from fastapi import status
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.main import app
from api.src.keywords.models import Domain, Niche, Subniche

pytestmark = [
    pytest.mark.asyncio,
    pytest.mark.keywords,
]


@pytest.fixture
async def test_domain(session: AsyncSession) -> Domain:
    """Create a test domain for subniche tests."""
    domain = Domain(id=uuid.uuid4(), name="Test Domain for Subniche")
    session.add(domain)
    await session.commit()
    return domain


@pytest.fixture
async def test_niche(session: AsyncSession, test_domain: Domain) -> Niche:
    """Create a test niche for subniche tests."""
    niche = Niche(id=uuid.uuid4(), name="Test Niche for Subniche", domain_id=test_domain.id)
    session.add(niche)
    await session.commit()
    return niche


async def test_create_subniche_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test creating a subniche returns correct status code."""
    subniche_data = {
        "name": "Test Subniche",
        "niche_id": str(test_niche.id),
    }
    
    response = await client.post(
        "/keywords/subniches/",
        headers=default_user_headers,
        json=subniche_data,
    )

    assert response.status_code == status.HTTP_201_CREATED


async def test_create_subniche_saved_in_db(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test created subniche is properly saved in database."""
    subniche_data = {
        "name": "Test Subniche DB",
        "niche_id": str(test_niche.id),
    }
    
    response = await client.post(
        "/keywords/subniches/",
        headers=default_user_headers,
        json=subniche_data,
    )

    created_subniche = await session.scalar(
        select(Subniche).where(Subniche.name == subniche_data["name"])
    )
    assert created_subniche is not None
    assert created_subniche.name == subniche_data["name"]
    assert created_subniche.niche_id == test_niche.id


async def test_get_subniche_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test getting a subniche returns correct status code."""
    # Create test subniche first
    subniche = Subniche(id=uuid.uuid4(), name="Test Subniche Get", niche_id=test_niche.id)
    session.add(subniche)
    await session.commit()

    response = await client.get(
        f"/keywords/subniches/{subniche.id}",
        headers=default_user_headers,
    )

    assert response.status_code == status.HTTP_200_OK


async def test_get_subniche_data(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test getting a subniche returns correct data."""
    # Create test subniche first
    subniche = Subniche(id=uuid.uuid4(), name="Test Subniche Get Data", niche_id=test_niche.id)
    session.add(subniche)
    await session.commit()

    response = await client.get(
        f"/keywords/subniches/{subniche.id}",
        headers=default_user_headers,
    )

    subniche_data = response.json()
    assert subniche_data["name"] == subniche.name
    assert subniche_data["id"] == str(subniche.id)
    assert subniche_data["niche_id"] == str(test_niche.id)


async def test_get_subniches_by_niche_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test getting subniches by niche returns correct status code."""
    response = await client.get(
        f"/keywords/niches/{test_niche.id}/subniches/",
        headers=default_user_headers,
    )

    assert response.status_code == status.HTTP_200_OK


async def test_get_subniches_by_niche_data(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test getting subniches by niche returns correct data."""
    # Create test subniches first
    subniches = [
        Subniche(id=uuid.uuid4(), name=f"Test Subniche Niche {i}", niche_id=test_niche.id)
        for i in range(3)
    ]
    for subniche in subniches:
        session.add(subniche)
    await session.commit()

    response = await client.get(
        f"/keywords/niches/{test_niche.id}/subniches/",
        headers=default_user_headers,
    )

    subniches_data = response.json()
    assert len(subniches_data) >= 3  # There might be other subniches from other tests
    assert all(isinstance(s["id"], str) for s in subniches_data)
    assert all(isinstance(s["name"], str) for s in subniches_data)
    assert all(s["niche_id"] == str(test_niche.id) for s in subniches_data)
    # Verify our test subniches are in the list
    subniche_names = [s["name"] for s in subniches_data]
    assert all(s.name in subniche_names for s in subniches)


async def test_update_subniche_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test updating a subniche returns correct status code."""
    # Create test subniche first
    subniche = Subniche(id=uuid.uuid4(), name="Test Subniche Update", niche_id=test_niche.id)
    session.add(subniche)
    await session.commit()

    update_data = {
        "name": "Updated Subniche Name",
    }

    response = await client.patch(
        f"/keywords/subniches/{subniche.id}",
        headers=default_user_headers,
        json=update_data,
    )

    assert response.status_code == status.HTTP_200_OK


async def test_update_subniche_in_db(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test subniche is properly updated in database."""
    # Create test subniche first
    subniche = Subniche(id=uuid.uuid4(), name="Test Subniche Update DB", niche_id=test_niche.id)
    session.add(subniche)
    await session.commit()

    update_data = {
        "name": "Updated Subniche Name DB",
    }

    await client.patch(
        f"/keywords/subniches/{subniche.id}",
        headers=default_user_headers,
        json=update_data,
    )

    updated_subniche = await session.get(Subniche, subniche.id)
    assert updated_subniche is not None
    assert updated_subniche.name == update_data["name"]
    assert updated_subniche.niche_id == test_niche.id


async def test_delete_subniche_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test deleting a subniche returns correct status code."""
    # Create test subniche first
    subniche = Subniche(id=uuid.uuid4(), name="Test Subniche Delete", niche_id=test_niche.id)
    session.add(subniche)
    await session.commit()

    response = await client.delete(
        f"/keywords/subniches/{subniche.id}",
        headers=default_user_headers,
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_delete_subniche_from_db(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test subniche is properly deleted from database."""
    # Create test subniche first
    subniche = Subniche(id=uuid.uuid4(), name="Test Subniche Delete DB", niche_id=test_niche.id)
    session.add(subniche)
    await session.commit()

    await client.delete(
        f"/keywords/subniches/{subniche.id}",
        headers=default_user_headers,
    )

    deleted_subniche = await session.get(Subniche, subniche.id)
    assert deleted_subniche is None


async def test_list_subniches_status_code(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
) -> None:
    """Test listing subniches returns correct status code."""
    response = await client.get(
        "/keywords/subniches/",
        headers=default_user_headers,
    )

    assert response.status_code == status.HTTP_200_OK


async def test_list_subniches_data(
    client: AsyncClient,
    default_user_headers: dict[str, str],
    session: AsyncSession,
    test_niche: Niche,
) -> None:
    """Test listing subniches returns correct data."""
    # Create test subniches first
    subniches = [
        Subniche(id=uuid.uuid4(), name=f"Test Subniche List {i}", niche_id=test_niche.id)
        for i in range(3)
    ]
    for subniche in subniches:
        session.add(subniche)
    await session.commit()

    response = await client.get(
        "/keywords/subniches/",
        headers=default_user_headers,
    )

    subniches_data = response.json()
    assert len(subniches_data) >= 3  # There might be other subniches from other tests
    assert all(isinstance(s["id"], str) for s in subniches_data)
    assert all(isinstance(s["name"], str) for s in subniches_data)
    # Verify our test subniches are in the list
    subniche_names = [s["name"] for s in subniches_data]
    assert all(s.name in subniche_names for s in subniches) 