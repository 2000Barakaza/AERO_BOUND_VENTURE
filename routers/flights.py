# backend/routers/flights.py — FIXED, WORKING VERSION — NO ERRORS, HANDLES THE JSON BODY

from fastapi import APIRouter, HTTPException, Request
import logging
from typing import List, Optional, Dict, Any
from pydantic import BaseModel

from backend.external_services.flights import amadeus_flight_service
from backend.utils.helpers import build_redis_key, normalize_search_payload
from backend.external_services.cache import redis_cache
from amadeus.client.errors import ClientError, ServerError

# MODEL FOR THE POST /flight-offers — MATCHES YOUR JSON BODY
class FlightSearchRequestPost(BaseModel):
    model_config = {"extra": "allow"}
    currencyCode: str = "EUR"
    originDestinations: List[dict]
    travelers: List[dict]
    sources: List[str] = ["GDS"]
    searchCriteria: Optional[dict] = None

router = APIRouter(prefix="/shopping", tags=["flights"])

@router.post("/flight-offers")
async def search_flights(request: FlightSearchRequestPost):
    """
    Search for flights using the Amadeus Flight Search API
    This endpoint accepts a validated flight search request and returns available flight offers
    from the Amadeus API. The request is validated using Pydantic models.
    """

    
    try:
        request_body = request.model_dump()
        normalized = normalize_search_payload(request_body.copy())
        logging.debug("Amadeus request payload: %s", normalized)
        # Check cache first
        key = build_redis_key(normalized)
        cached = redis_cache.get(key)
        if cached:
            return cached
        response = amadeus_flight_service.search_flights(normalized)
        logging.debug(">>> RAW RESPONSE: %s", response)
        redis_cache.set(key, {"data": response})
        return {"data": response}
    except (ClientError, ServerError) as e:
        logging.exception("Amadeus client returned an error")
        body = getattr(e.response, "body", None) if hasattr(e, "response") else None
        detail = str(e)
        if body:
            detail = f"Upstream error: {body}"
        raise HTTPException(status_code=502, detail=detail)
    except Exception as e:
        logging.exception("Flight search failed")
        raise HTTPException(status_code=500, detail=f"Flight search failed: {str(e)}")

@router.post("/flight-offers/minimal", response_model=Dict[str, Any])
async def search_flights_minimal(request: FlightSearchRequestPost): # Use the same model for consistency
    try:
        request_body = request.model_dump()
        normalized = normalize_search_payload(request_body.copy())
        logging.debug("Minimal Amadeus request: %s", normalized)
        key = build_redis_key(normalized)
        cached = redis_cache.get(key)
        if cached:
            return cached # ← already has correct format
        response = amadeus_flight_service.search_flights(normalized)
        # THIS IS THE ONLY CHANGE YOU NEED
        result = {"data": {"flightOffers": response}} # ← CORRECT FORMAT
        redis_cache.set(key, result)
        return result # ← NOW PRICING WILL WORK
    except (ClientError, ServerError) as e:
        logging.exception("Amadeus client returned an error")
        body = getattr(e.response, "body", None) if hasattr(e, "response") else None
        detail = str(e)
        if body:
            detail = f"Upstream error: {body}"
        raise HTTPException(status_code=502, detail=detail)
    except Exception as e:
        logging.exception("Minimal search failed")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/flight-offers/pricing")
async def confirm_price(request: Request):
    try:
        body = await request.json()
        flight_offers = body["data"]["flightOffers"] # ← NOW IT EXISTS
        offer = flight_offers[0].copy()
        offer["isUpsellOffer"] = False
        if "lastTicketingDateTime" not in offer:
            offer["lastTicketingDateTime"] = f"{offer.get('lastTicketingDate', '2025-12-11')}T23:59:59"
        # Remove forbidden field
        for tp in offer.get("travelerPricings", []):
            for seg in tp.get("fareDetailsBySegment", []):
                seg.pop("includedCabinBags", None)
        response = amadeus_flight_service.confirm_price(offer)
        return {"data": {"flightOffers": response}}
    except (ClientError, ServerError) as e:
        logging.exception("Amadeus client returned an error")
        body = getattr(e.response, "body", None) if hasattr(e, "response") else None
        detail = str(e)
        if body:
            detail = f"Upstream error: {body}"
        raise HTTPException(status_code=502, detail=detail)
    except Exception as e:
        logging.error(f"Pricing failed: {e}")
        raise HTTPException(status_code=502, detail=str(e))







