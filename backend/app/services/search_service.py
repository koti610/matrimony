"""
Elasticsearch-backed profile search. Postgres (profiles table) is the
source of truth for every field; this index is a denormalized,
search/filter-optimized copy rebuilt on every profile create/update/
moderation change (see index_profile()) - not a cache the app reads
through, a genuinely separate read path built for the one query pattern
(faceted filter + free text over a large profile set) Postgres itself
is awkward at.

A profile is indexed regardless of moderation status (so admin tooling
could search all statuses later), but the member-facing search always
filters status=approved - see search_profiles().
"""
import logging
from datetime import date, datetime
from typing import Optional

from elasticsearch import Elasticsearch, NotFoundError

from app.core.config import settings
from app.core.text_utils import normalize_free_text

logger = logging.getLogger("matrimony.search")

_client: Optional[Elasticsearch] = None

_INDEX_MAPPING = {
    "mappings": {
        "properties": {
            "profile_id": {"type": "keyword"},
            "user_id": {"type": "keyword"},
            "full_name": {"type": "text"},
            "gender": {"type": "keyword"},
            "age": {"type": "integer"},
            "height_cm": {"type": "integer"},
            "marital_status": {"type": "keyword"},
            "mother_tongue": {"type": "keyword"},
            "religion": {"type": "keyword"},
            "caste": {"type": "keyword"},
            "country": {"type": "keyword"},
            "state": {"type": "keyword"},
            "city": {"type": "keyword"},
            "highest_education": {"type": "text", "fields": {"raw": {"type": "keyword"}}},
            "occupation": {"type": "text", "fields": {"raw": {"type": "keyword"}}},
            "annual_income": {"type": "integer"},
            "star_nakshatra": {"type": "keyword"},
            "raasi_moon_sign": {"type": "keyword"},
            "about_me": {"type": "text"},
            "primary_photo": {"type": "keyword", "index": False},
            "photo_privacy": {"type": "keyword", "index": False},
            "status": {"type": "keyword"},
            "is_verified": {"type": "boolean"},
            "is_boosted": {"type": "boolean"},
            "is_hidden": {"type": "boolean"},
            "created_at": {"type": "date"},
        }
    }
}


def get_client() -> Elasticsearch:
    global _client
    if _client is None:
        _client = Elasticsearch(settings.ELASTICSEARCH_URL)
    return _client


def ensure_index() -> None:
    """Called once at app startup - idempotent."""
    client = get_client()
    if not client.indices.exists(index=settings.PROFILES_INDEX):
        client.indices.create(index=settings.PROFILES_INDEX, body=_INDEX_MAPPING)
        logger.info("Created Elasticsearch index '%s'", settings.PROFILES_INDEX)


def _age_from_dob(dob: date) -> int:
    today = date.today()
    years = today.year - dob.year
    if (today.month, today.day) < (dob.month, dob.day):
        years -= 1
    return years


def _primary_photo(photos) -> Optional[str]:
    if not photos:
        return None
    for p in photos:
        if p.get("is_primary"):
            return p.get("url")
    return photos[0].get("url")


def index_profile(profile) -> None:
    doc = {
        "profile_id": str(profile.id),
        "user_id": str(profile.user_id),
        "full_name": profile.full_name,
        "gender": profile.gender.value if hasattr(profile.gender, "value") else profile.gender,
        "age": _age_from_dob(profile.date_of_birth) if profile.date_of_birth else None,
        "height_cm": profile.height_cm,
        "marital_status": profile.marital_status,
        "mother_tongue": profile.mother_tongue,
        "religion": profile.religion,
        "caste": normalize_free_text(profile.caste),
        "country": profile.country,
        "state": profile.state,
        "city": normalize_free_text(profile.city),
        "highest_education": profile.highest_education,
        "occupation": profile.occupation,
        "annual_income": profile.annual_income,
        "star_nakshatra": profile.star_nakshatra,
        "raasi_moon_sign": profile.raasi_moon_sign,
        "about_me": profile.about_me,
        "primary_photo": _primary_photo(profile.photos),
        "photo_privacy": profile.photo_privacy,
        "status": profile.status.value if hasattr(profile.status, "value") else profile.status,
        "is_verified": bool(profile.is_verified),
        "is_boosted": bool(profile.boost_until and profile.boost_until > datetime.utcnow()),
        "is_hidden": bool(profile.is_hidden),
        "created_at": (profile.created_at or datetime.utcnow()).isoformat(),
    }
    try:
        get_client().index(index=settings.PROFILES_INDEX, id=str(profile.id), document=doc)
    except Exception:
        # Search is a convenience layer over Postgres, not the system of
        # record - a transient ES hiccup should never fail the profile
        # save the user is actually waiting on.
        logger.exception("Failed to index profile %s into Elasticsearch", profile.id)


def delete_profile_doc(profile_id) -> None:
    try:
        get_client().delete(index=settings.PROFILES_INDEX, id=str(profile_id))
    except NotFoundError:
        pass
    except Exception:
        logger.exception("Failed to delete profile %s from Elasticsearch", profile_id)


def search_profiles(filters, searcher_gender: str, exclude_profile_id=None, exclude_profile_ids=None) -> dict:
    """Member-facing search: always opposite-gender, always approved -
    matching the standard matrimony-site default (a man's search shows
    women and vice versa)."""
    opposite = "female" if searcher_gender == "male" else "male"

    must = []
    filter_clauses = [
        {"term": {"status": "approved"}},
        {"term": {"gender": opposite}},
        {"term": {"is_hidden": False}},
    ]

    if filters.q:
        must.append({
            "multi_match": {
                "query": filters.q,
                "fields": ["full_name^2", "about_me", "occupation", "city"],
                "fuzziness": "AUTO",
            }
        })

    def add_range(field, lo, hi):
        clause = {}
        if lo is not None:
            clause["gte"] = lo
        if hi is not None:
            clause["lte"] = hi
        if clause:
            filter_clauses.append({"range": {field: clause}})

    add_range("age", filters.age_min, filters.age_max)
    add_range("height_cm", filters.height_min_cm, filters.height_max_cm)
    if filters.income_min is not None:
        filter_clauses.append({"range": {"annual_income": {"gte": filters.income_min}}})

    def add_terms(field, values):
        if values:
            filter_clauses.append({"terms": {field: values}})

    add_terms("marital_status", filters.marital_status)
    add_terms("religion", filters.religion)
    add_terms("caste", [normalize_free_text(c) for c in filters.caste] if filters.caste else None)
    add_terms("mother_tongue", filters.mother_tongue)

    if filters.city:
        filter_clauses.append({"term": {"city": normalize_free_text(filters.city)}})
    if filters.state:
        filter_clauses.append({"term": {"state": filters.state}})
    if filters.highest_education:
        filter_clauses.append({"match": {"highest_education": filters.highest_education}})
    if filters.occupation:
        filter_clauses.append({"match": {"occupation": filters.occupation}})

    excluded_ids = {str(p) for p in (exclude_profile_ids or [])}
    if exclude_profile_id:
        excluded_ids.add(str(exclude_profile_id))
    if excluded_ids:
        filter_clauses.append({"bool": {"must_not": [{"terms": {"profile_id": list(excluded_ids)}}]}})

    query = {"bool": {"filter": filter_clauses}}
    if must:
        query["bool"]["must"] = must

    # Boosted (paid spotlight) profiles rank first, then verified profiles,
    # then relevance/recency - the same tiering real matrimony sites use.
    sort = (
        ["_score", {"is_boosted": "desc"}, {"is_verified": "desc"}] if filters.q
        else [{"is_boosted": "desc"}, {"is_verified": "desc"}, {"created_at": "desc"}]
    )
    frm = max(0, (filters.page - 1) * filters.page_size)

    resp = get_client().search(
        index=settings.PROFILES_INDEX,
        query=query,
        sort=sort,
        from_=frm,
        size=filters.page_size,
    )
    total = resp["hits"]["total"]["value"]
    hits = [h["_source"] for h in resp["hits"]["hits"]]
    return {"total": total, "hits": hits}
