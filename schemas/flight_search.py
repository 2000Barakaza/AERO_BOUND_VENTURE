from typing import List, Optional
import re
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class DepartureDateTimeRange(BaseModel):
    date: str = Field(
        ...,
        description="Departure date in YYYY-MM-DD format (ISO 8601). Must be in the future for test environment.",
        example="2026-06-15"
    )
    time: str = Field(
        ...,
        description="Departure time in HH:MM:SS format (24-hour). Required by current model.",
        example="10:00:00"
    )

    @field_validator("date")
    @classmethod
    def validate_date(cls, v: str) -> str:
        # enforce YYYY-MM-DD
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", v):
            raise ValueError("date must be in YYYY-MM-DD format")
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except Exception:
            raise ValueError("date must be a valid calendar date")
        return v

    @field_validator("time")
    @classmethod
    def validate_time(cls, v: str) -> str:
        # enforce HH:MM:SS
        if not re.match(r"^\d{2}:\d{2}:\d{2}$", v):
            raise ValueError("time must be in HH:MM:SS format")
        try:
            datetime.strptime(v, "%H:%M:%S")
        except Exception:
            raise ValueError("time must be a valid time in HH:MM:SS")
        return v


class OriginDestination(BaseModel):
    id: str = Field(..., description="Unique identifier for this leg (e.g., '1', '2')", example="1")
    originLocationCode: str = Field(..., description="IATA 3-letter airport/city code", example="JFK")
    destinationLocationCode: str = Field(..., description="IATA 3-letter airport/city code", example="LHR")
    departureDateTimeRange: DepartureDateTimeRange

    @field_validator("originLocationCode", "destinationLocationCode")
    @classmethod
    def validate_iata_code(cls, v: str) -> str:
        if not isinstance(v, str):
            raise ValueError("IATA code must be a string")
        v = v.strip().upper()
        if not re.match(r"^[A-Z]{3}$", v):
            raise ValueError("IATA codes must be 3 uppercase letters")
        return v


class Traveler(BaseModel):
    id: str = Field(..., description="Unique traveler ID", example="1")
    travelerType: str = Field(
        ...,
        description="ADULT, CHILD, HELD_INFANT, SEATED_INFANT",
        example="ADULT"
    )
    associatedAdultId: Optional[str] = Field(
        None,
        description="Required only for HELD_INFANT. ID of the accompanying adult.",
        example=None
    )

    @field_validator("travelerType")
    @classmethod
    def validate_traveler_type(cls, v: str) -> str:
        allowed = {"ADULT", "CHILD", "HELD_INFANT", "INFANT", "YOUNG_ADULT"}
        if not isinstance(v, str):
            raise ValueError("travelerType must be a string")
        v_up = v.strip().upper()
        if v_up not in allowed:
            raise ValueError(f"travelerType must be one of: {', '.join(sorted(allowed))}")
        return v_up


class AdditionalInformation(BaseModel):
    chargeableCheckedBags: bool = Field(..., description="Include checked baggage info in response")
    brandedFares: bool = Field(..., description="Return branded fare details (e.g., Basic, Main, Comfort)")
    fareRules: bool = Field(..., description="Include fare rules and conditions")


class PricingOptions(BaseModel):
    includedCheckedBagsOnly: bool = Field(
        ...,
        description="Return only offers where checked bags are included in the price"
    )


class CarrierRestrictions(BaseModel):
    blacklistedInEUAllowed: bool = Field(
        ...,
        description="Allow carriers blacklisted in EU (rarely needed)"
    )
    includedCarrierCodes: List[str] = Field(
        ...,
        min_items=1,
        description="At least one 2-letter IATA airline code is REQUIRED by Amadeus when this block is present",
        example=["BA", "AA", "UA", "LH"]
    )

    @field_validator("includedCarrierCodes", mode="before")
    @classmethod
    def validate_carrier_codes(cls, v):
        # accept comma separated string or list
        codes = v
        if isinstance(v, str):
            codes = [c.strip() for c in v.split(",") if c.strip()]
        if not isinstance(codes, list) or len(codes) == 0:
            raise ValueError("includedCarrierCodes must be a non-empty list of carrier codes")
        out = []
        for code in codes:
            c = str(code).strip().upper()
            if not re.match(r"^[A-Z0-9]{2,3}$", c):
                raise ValueError(f"invalid carrier code: {code}")
            if c in ("YY", "YYY"):
                raise ValueError(f"invalid carrier code: {code}")
            out.append(c)
        return out


class CabinRestriction(BaseModel):
    cabin: str = Field(..., description="ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST", example="ECONOMY")
    coverage: str = Field(..., description="MOST_SEGMENTS or ALL_SEGMENTS", example="MOST_SEGMENTS")
    originDestinationIds: List[str] = Field(default_factory=list, description="1")

    @field_validator("cabin")
    @classmethod
    def validate_cabin(cls, v: str) -> str:
        allowed = {"ECONOMY", "PREMIUM_ECONOMY", "BUSINESS", "FIRST"}
        v_up = str(v).strip().upper()
        if v_up not in allowed:
            raise ValueError(f"cabin must be one of: {', '.join(sorted(allowed))}")
        return v_up

    @field_validator("coverage")
    @classmethod
    def validate_coverage(cls, v: str) -> str:
        allowed = {"MOST_SEGMENTS", "ALL_SEGMENTS", "MINIMAL"}
        v_up = str(v).strip().upper()
        if v_up not in allowed:
            raise ValueError(f"coverage must be one of: {', '.join(sorted(allowed))}")
        return v_up


class ConnectionRestriction(BaseModel):
    airportChangeAllowed: bool = Field(..., description="Allow change of airport in connecting city")
    technicalStopsAllowed: bool = Field(..., description="Allow technical stops (non-commercial)")



class FlightFilters(BaseModel):
    crossBorderAllowed: bool = True
    moreOvernightsAllowed: bool = True
    returnToDepartureAirport: bool = True
    railSegmentAllowed: bool = True
    busSegmentAllowed: bool = True
    # Make these OPTIONAL → no more 400 errors
    carrierRestrictions: Optional[CarrierRestrictions] = None
    cabinRestrictions: List[CabinRestriction] = Field(default_factory=list)
    connectionRestriction: Optional[ConnectionRestriction] = None



class SearchCriteria(BaseModel):
    excludeAllotments: bool = Field(False, description="Exclude allotment/negotiated fares")
    addOneWayOffers: bool = Field(False, description="Only for round-trip: add one-way combinable offers")
    maxFlightOffers: int = Field(..., ge=1, le=250, description="Max number of offers to return", example=10)
    allowAlternativeFareOptions: bool = Field(False, description="Include alternative fare types")
    oneFlightOfferPerDay: bool = Field(False, description="Return only one offer per day")
    additionalInformation: AdditionalInformation
    pricingOptions: PricingOptions
    flightFilters: FlightFilters


class FlightSearchRequestPost(BaseModel):
    currencyCode: str = Field(
        "EUR",
        description="Currency for prices. Test environment strongly prefers EUR",
        example="EUR"
    )
    originDestinations: List[OriginDestination] = Field(..., min_items=1)
    travelers: List[Traveler] = Field(..., min_items=1)
    sources: List[str] = Field(
        ["GDS"],
        description="Data sources. Only 'GDS' works reliably in test environment",
        example=["GDS"]
    )
    searchCriteria: SearchCriteria

    @field_validator("sources", mode="before")
    @classmethod
    def validate_sources(cls, v):
        # allow comma-separated string or list
        srcs = v
        if isinstance(v, str):
            srcs = [s.strip() for s in v.split(",") if s.strip()]
        if not isinstance(srcs, list) or len(srcs) == 0:
            raise ValueError("sources must be a non-empty list")
        out = []
        for s in srcs:
            su = str(s).strip().upper()
            if su not in ("GDS", "ALL", "SYSTEM"):
                raise ValueError(f"invalid source: {s}")
            out.append(su)
        return out


# Optional: lighter GET version (you already have it)
class FlightSearchRequestGet(BaseModel):
    originLocationCode: str = Field(..., example="JFK")
    destinationLocationCode: str = Field(..., example="LHR")
    departureDate: str = Field(..., description="YYYY-MM-DD", example="2026-06-15")
    adults: int = Field(1, ge=1, le=9)
    max: int = Field(5, ge=1, le=250)
    returnDate: Optional[str] = Field(None, example="2026-06-25")
    children: Optional[int] = Field(None, ge=0, le=9)
    infants: Optional[int] = Field(None, ge=0, le=9)
    travelClass: Optional[str] = Field(None, example="ECONOMY")
    includedAirlineCodes: Optional[str] = Field(None, example="BA,AA")
    excludedAirlineCodes: Optional[str] = None
    nonStop: Optional[bool] = None
    currencyCode: str = Field("USD", example="USD")
    maxPrice: Optional[int] = None


# MINIMAL REQUEST MODEL - Amadeus compatible, all constraints built-in
# Use this if complex searches fail with code 2668
#class MinimalOriginDestination(BaseModel):
#    id: str = Field(..., description="Leg identifier", example="1")
#    originLocationCode: str = Field(..., description="3-letter IATA code", example="JFK")
#    destinationLocationCode: str = Field(..., description="3-letter IATA code", example="LHR")
#    departureDateTimeRange: DepartureDateTimeRange

class MinimalFlightSearchRequest(BaseModel):
    model_config = {"extra": "allow"}  # ← THIS IS THE WINNER
    currencyCode: str = "EUR"
    originDestinations: List[dict]
    travelers: List[dict]
    sources: List[str] = ["GDS"]
    searchCriteria: Optional[dict] = None


class MinimalTraveler(BaseModel):
    id: str = Field(..., description="Traveler ID", example="1")
    travelerType: str = Field(..., description="ADULT, CHILD, HELD_INFANT", example="ADULT")
    associatedAdultId: Optional[str] = None


class MinimalAdditionalInformation(BaseModel):
    chargeableCheckedBags: bool = True
    brandedFares: bool = True


class MinimalSearchCriteria(BaseModel):
    maxFlightOffers: int = Field(10, ge=1, le=250)
    additionalInformation: MinimalAdditionalInformation


class MinimalFlightSearchRequest(BaseModel):
    """
    Minimal flight search request - guaranteed to work with Amadeus API.
    Avoid complex constraints. Use this if code 2668 persists.
    """
    currencyCode: str = Field("EUR", example="EUR")
    originDestinations: List[OriginDestination] = Field(..., min_items=1)
    travelers: List[MinimalTraveler] = Field(..., min_items=1)
    sources: List[str] = Field(["GDS"], example=["GDS"])
    searchCriteria: MinimalSearchCriteria










