import logging
import math
from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, Optional

import aiohttp
import pandas as pd
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from api.src.projects.models import Project

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = ["domain", "niche", "name", "url", "status_project"]

OPTIONAL_COLUMNS = ["commission_policy", "reward_policy", "other_policy"]

ALL_COLUMNS = REQUIRED_COLUMNS + OPTIONAL_COLUMNS
IMPORT_SESSIONS = {}
VALID_PROJECT_STATUS = [
    "Exploring",
    "Pending",
    "Rejected",
    "Approved",
    "Not_Approved",
    "Approved_Running",
    "Running",
    "Unverified",
    "Verified",
    "Abandoned",
]

VALID_DATA_STATUS = ["Pending", "Verified", "Unverified", "Error"]

VALID_WITHDRAWAL_STATUS = ["Available", "Restricted", "Suspended", "Not_Available"]

VALID_RUN_APPROVAL = ["Approved", "Pending", "Rejected", "Not_Required"]

# Column mapping from import file to database fields
# Note: category, niche, subniche are handled separately and converted to IDs
IMPORT_TO_DB_MAPPING = {
    # Basic fields
    "name": "name",
    "url": "url",
    "status_project": "status_project",
    "status_data": "status_data",
    # Date fields (will be parsed)
    "start_date": "start_date",
    "update_date": "update_date",
    # Content fields
    "introduction": "introduction",
    "commission_policy": "commission_policy",
    "reward_policy": "reward_policy",
    "other_policy": "other_policy",
    # Status fields
    "withdrawal_status": "withdrawal_status",
    "traffic_info": "traffic_info",
    "evaluation_reason": "evaluation_reason",
    # Evaluation fields
    "score_pre_run_check": "score_pre_run_check",
    "run_approval": "run_approval",
    "leader_note": "leader_note",
    "score_post_test_run_summary": "score_post_test_run_summary",
    "run_level": "run_level",
    "stop_reason": "stop_reason",
    # Import tracking
    "type_import_project": "type_import_project",
    "id_ai_extracted_project": "id_ai_extracted_project",
    "note": "note",
}

# Supported file formats
SUPPORTED_FORMATS = {
    ".xlsx": "Excel 2007+",
    ".xls": "Excel 97-2003",
    ".csv": "CSV",
    ".tsv": "TSV",
}


def validate_excel_version(file_content):
    """Validate Excel file version - only accept 2007+ (.xlsx)"""
    try:
        # Check if it's a valid Excel file by trying to read it
        df = pd.read_excel(file_content, engine="openpyxl")
        return True, None
    except Exception as e:
        return False, str(e)


def read_file_by_format(file_content, file_extension):
    """Read file based on its format"""
    try:
        if file_extension.lower() == ".xlsx":
            return pd.read_excel(file_content, engine="openpyxl")
        elif file_extension.lower() == ".xls":
            return pd.read_excel(file_content, engine="xlrd")
        elif file_extension.lower() == ".csv":
            return pd.read_csv(file_content)
        elif file_extension.lower() == ".tsv":
            return pd.read_csv(file_content, sep="\t")
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
    except Exception as e:
        raise ValueError(f"Error reading file: {str(e)}")


def clean_row(row_data):
    """
    Clean row data by converting NaN, inf, -inf to None
    """
    cleaned = {}
    for key, value in row_data.items():
        if isinstance(value, float):
            if math.isnan(value) or math.isinf(value):
                cleaned[key] = None
            else:
                cleaned[key] = value
        elif pd.isna(value):
            cleaned[key] = None
        else:
            cleaned[key] = value
    return cleaned


async def validate_url(url: str) -> Dict[str, Any]:
    """
    Validate URL accessibility
    """
    try:
        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            start_time = datetime.now()
            async with session.get(url, allow_redirects=True) as response:
                end_time = datetime.now()
                response_time = (end_time - start_time).total_seconds()

                return {
                    "is_valid": response.status < 400,
                    "status_code": response.status,
                    "error_message": None,
                    "response_time": response_time,
                }
    except Exception as e:
        return {
            "is_valid": False,
            "status_code": None,
            "error_message": str(e),
            "response_time": None,
        }


def map_import_data_to_db_fields(row_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Map import data fields to database fields using IMPORT_TO_DB_MAPPING
    """
    mapped_data = {}
    for import_col, db_field in IMPORT_TO_DB_MAPPING.items():
        if import_col in row_data:
            mapped_data[db_field] = row_data[import_col]
    return mapped_data


def generate_sample_import_data():
    """
    Generate sample import data for testing with comprehensive fields
    """
    sample_data = [
        {
            # Required fields
            "domain": "Technology",
            "niche": "Software",
            "name": "Sample Tech Project 1",
            "url": "https://example.com/tech1",
            "status_project": "Exploring",
            # Optional basic info
            "subniche": "Test Sub-niche 1",
            "status_data": "Pending",
            "project_staff_id": "550e8400-e29b-41d4-a716-446655440000",
            # Date fields
            "start_date": "2024-01-15",
            "update_date": "2024-01-20",
            # Content fields
            "introduction": "This is a sample technology project for software development",
            "commission_policy": "10% commission on all sales",
            "reward_policy": "5% bonus for top performers",
            "other_policy": "No gambling or adult content",
            # Status and evaluation fields
            "withdrawal_status": "Available",
            "traffic_info": "10K monthly visitors, organic traffic focused",
            "evaluation_reason": "Good potential for growth",
            "score_pre_run_check": "8.5/10 - Excellent technical setup",
            "run_approval": "Approved",
            "leader_note": "Approved for immediate launch",
            "score_post_test_run_summary": "9.0/10 - Exceeded expectations",
            "run_level": "3.5",
            "stop_reason": "",
            # Import tracking
            "type_import_project": "Manual Excel Import",
            "id_ai_extracted_project": "AI_TECH_001",
            "note": "High priority project with good ROI potential",
        },
        {
            # Required fields
            "domain": "Finance",
            "niche": "Investment",
            "name": "Sample Finance Project 2",
            "url": "https://example.com/finance2",
            "status_project": "Pending",
            # Optional basic info
            "subniche": "Test Sub-niche 2",
            "status_data": "Unverified",
            "project_staff_id": "550e8400-e29b-41d4-a716-446655440001",
            # Date fields
            "start_date": "15/01/2024",  # Different date format
            "update_date": "20/01/2024",
            # Content fields
            "introduction": "Financial investment platform with advanced analytics",
            "commission_policy": "15% commission on investments",
            "reward_policy": "10% bonus for qualified leads",
            "other_policy": "Must comply with financial regulations",
            # Status and evaluation fields
            "withdrawal_status": "Restricted",
            "traffic_info": "25K monthly visitors, paid ads focused",
            "evaluation_reason": "Requires compliance review",
            "score_pre_run_check": "7.0/10 - Needs regulatory clearance",
            "run_approval": "Pending",
            "leader_note": "Waiting for legal team approval",
            "score_post_test_run_summary": "",
            "run_level": "2.8",
            "stop_reason": "",
            # Import tracking
            "type_import_project": "Automated API Import",
            "id_ai_extracted_project": "AI_FIN_002",
            "note": "Requires additional compliance documentation",
        },
        {
            # Required fields
            "domain": "Health",
            "niche": "Fitness",
            "name": "Sample Health Project 3",
            "url": "https://example.com/health3",
            "status_project": "Approved",
            # Optional basic info
            "subniche": "Test Sub-niche 3",
            "status_data": "Verified",
            "project_staff_id": "550e8400-e29b-41d4-a716-446655440002",
            # Date fields
            "start_date": "2024-01-10",
            "update_date": "2024-01-25",
            # Content fields
            "introduction": "Comprehensive fitness tracking and nutrition platform",
            "commission_policy": "12% commission on subscriptions",
            "reward_policy": "8% bonus for recurring customers",
            "other_policy": "No medical claims without certification",
            # Status and evaluation fields
            "withdrawal_status": "Available",
            "traffic_info": "50K monthly visitors, social media driven",
            "evaluation_reason": "Strong market fit and user engagement",
            "score_pre_run_check": "9.2/10 - Outstanding performance metrics",
            "run_approval": "Approved",
            "leader_note": "Fast-track for scaling",
            "score_post_test_run_summary": "9.5/10 - Top performer",
            "run_level": "4.2",
            "stop_reason": "",
            # Import tracking
            "type_import_project": "Manual Excel Import",
            "id_ai_extracted_project": "AI_HEALTH_003",
            "note": "Flagship project with excellent metrics",
        },
    ]
    return sample_data


def parse_date_string(date_str: str) -> Optional[datetime.date]:
    """
    Parse date string in various formats to date object
    Supports: YYYY-MM-DD, DD/MM/YYYY, MM/DD/YYYY, DD-MM-YYYY
    """
    if not date_str or pd.isna(date_str):
        return None

    date_str = str(date_str).strip()
    if not date_str:
        return None

    # Try different date formats
    date_formats = [
        "%Y-%m-%d",  # 2024-01-15
        "%d/%m/%Y",  # 15/01/2024
        "%m/%d/%Y",  # 01/15/2024
        "%d-%m-%Y",  # 15-01-2024
        "%Y/%m/%d",  # 2024/01/15
    ]

    for fmt in date_formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue

    return None


def parse_decimal_string(decimal_str: str) -> Optional[Decimal]:
    """
    Parse decimal string to Decimal object
    """
    if not decimal_str or pd.isna(decimal_str):
        return None

    decimal_str = str(decimal_str).strip()
    if not decimal_str:
        return None

    try:
        return Decimal(decimal_str)
    except (ValueError, TypeError):
        return None


def validate_field_value(field_name: str, value: Any) -> Dict[str, Any]:
    """
    Validate field value based on field type and constraints
    Returns: {"is_valid": bool, "error_message": str, "parsed_value": Any}
    """
    if not value or pd.isna(value):
        return {"is_valid": True, "error_message": None, "parsed_value": None}

    value_str = str(value).strip()
    if not value_str:
        return {"is_valid": True, "error_message": None, "parsed_value": None}

    # Status field validations
    if field_name == "status_project":
        if value_str not in VALID_PROJECT_STATUS:
            return {
                "is_valid": False,
                "error_message": f"Invalid status_project '{value_str}'. Valid values: {', '.join(VALID_PROJECT_STATUS)}",
                "parsed_value": None,
            }
        return {"is_valid": True, "error_message": None, "parsed_value": value_str}

    elif field_name == "status_data":
        if value_str not in VALID_DATA_STATUS:
            return {
                "is_valid": False,
                "error_message": f"Invalid status_data '{value_str}'. Valid values: {', '.join(VALID_DATA_STATUS)}",
                "parsed_value": None,
            }
        return {"is_valid": True, "error_message": None, "parsed_value": value_str}

    elif field_name == "withdrawal_status":
        if value_str not in VALID_WITHDRAWAL_STATUS:
            return {
                "is_valid": False,
                "error_message": f"Invalid withdrawal_status '{value_str}'. Valid values: {', '.join(VALID_WITHDRAWAL_STATUS)}",
                "parsed_value": None,
            }
        return {"is_valid": True, "error_message": None, "parsed_value": value_str}

    elif field_name == "run_approval":
        if value_str not in VALID_RUN_APPROVAL:
            return {
                "is_valid": False,
                "error_message": f"Invalid run_approval '{value_str}'. Valid values: {', '.join(VALID_RUN_APPROVAL)}",
                "parsed_value": None,
            }
        return {"is_valid": True, "error_message": None, "parsed_value": value_str}

    # Date field validations
    elif field_name in ["start_date", "update_date"]:
        parsed_date = parse_date_string(value_str)
        if parsed_date is None:
            return {
                "is_valid": False,
                "error_message": f"Invalid date format for {field_name}. Use YYYY-MM-DD, DD/MM/YYYY, or similar formats",
                "parsed_value": None,
            }
        return {"is_valid": True, "error_message": None, "parsed_value": parsed_date}

    # Decimal field validation
    elif field_name == "run_level":
        parsed_decimal = parse_decimal_string(value_str)
        if parsed_decimal is None:
            return {
                "is_valid": False,
                "error_message": f"Invalid decimal format for {field_name}",
                "parsed_value": None,
            }
        return {"is_valid": True, "error_message": None, "parsed_value": parsed_decimal}

    # URL validation
    elif field_name == "url":
        if not (value_str.startswith("http://") or value_str.startswith("https://")):
            return {
                "is_valid": False,
                "error_message": "URL must start with http:// or https://",
                "parsed_value": None,
            }
        return {"is_valid": True, "error_message": None, "parsed_value": value_str}

    # Default: accept as string
    return {"is_valid": True, "error_message": None, "parsed_value": value_str}


async def enhanced_row_validation(
    row_data: Dict, domain_lookup: Dict, niche_lookup: Dict, db: AsyncSession
) -> Dict:
    """Enhanced validation for a single row"""
    errors = []
    is_valid = True
    mapped_data = {}

    try:
        # 1. Required fields validation
        for col in REQUIRED_COLUMNS:
            if not row_data.get(col):
                errors.append({"field": col, "error": f"{col} is required"})
                is_valid = False

        # 2. Domain validation and mapping
        domain_val = row_data.get("domain")
        if domain_val:
            domain_id = domain_lookup.get(domain_val) or domain_lookup.get(
                domain_val.lower()
            )
            if domain_id:
                mapped_data["domain_id"] = domain_id
            else:
                errors.append(
                    {"field": "domain", "error": "Domain not found in database"}
                )
                is_valid = False

        # 3. Niche validation and mapping
        niche_val = row_data.get("niche")
        if niche_val:
            niche_id = niche_lookup.get(niche_val) or niche_lookup.get(
                niche_val.lower()
            )
            if niche_id:
                mapped_data["niche_id"] = niche_id
            else:
                errors.append(
                    {"field": "niche", "error": "Niche not found in database"}
                )
                is_valid = False

        # 4. Status validation
        status_project_val = row_data.get("status_project")
        if status_project_val:
            status_lower = status_project_val.lower()
            valid_statuses_lower = [status.lower() for status in VALID_PROJECT_STATUS]
            if status_lower not in valid_statuses_lower:
                errors.append(
                    {"field": "status_project", "error": "Invalid project status"}
                )
                is_valid = False

        # 5. URL format validation (basic)
        url_val = row_data.get("url")
        if url_val and not url_val.startswith(("http://", "https://")):
            errors.append(
                {"field": "url", "error": "URL must start with http:// or https://"}
            )
            is_valid = False

        # 6. Duplicate check
        duplicate_info = None
        if row_data.get("name") and row_data.get("url"):
            result = await db.execute(
                select(Project).where(
                    or_(
                        Project.name.ilike(row_data["name"]),
                        Project.url.ilike(row_data["url"]),
                    )
                )
            )
            existing = result.scalars().first()
            if existing:
                duplicate_info = {
                    "existing_id": existing.id,
                    "existing_name": existing.name,
                    "existing_url": existing.url,
                }
                errors.append(
                    {
                        "field": "duplicate",
                        "error": "Project with same name or URL already exists",
                    }
                )
                is_valid = False

        # 7. Build mapped data for successful rows
        if is_valid:
            mapped_data.update(
                {
                    "name": row_data.get("name"),
                    "url": row_data.get("url"),
                    "introduction": row_data.get("introduction"),
                    "commission_policy": row_data.get("commission_policy"),
                    "reward_policy": row_data.get("reward_policy"),
                    "other_policy": row_data.get("other_policy"),
                    "traffic_info": row_data.get("traffic_info"),
                    "status_project": row_data.get("status_project", "Đang tìm hiểu"),
                    "status_data": "Chưa có dữ liệu",
                    "start_date": datetime.now().date(),
                    "update_date": datetime.now().date(),
                }
            )

        return {
            "is_valid": is_valid,
            "errors": errors,
            "duplicate_info": duplicate_info,
            "mapped_data": mapped_data if is_valid else None,
        }

    except Exception as e:
        return {
            "is_valid": False,
            "errors": [{"field": "system", "error": f"Validation error: {str(e)}"}],
            "duplicate_info": None,
            "mapped_data": None,
        }
