from pydantic import BaseModel, Field
import enum
from typing import Any, Optional, List, Dict

from backend.schemas.flight_search import Traveler

class TravelerType(str, enum.Enum):
    ADULT = "ADULT"
    CHILD = "CHILD"
    HELD_INFANT = "HELD_INFANT"

class CabinType(str, enum.Enum):
    ECONOMY = "ECONOMY"
    PREMIUM_ECONOMY = "PREMIUM_ECONOMY"
    BUSINESS = "BUSINESS"
    FIRST = "FIRST"

# === ALL DEPENDENCIES FIRST ===
class CarrierRestrictions(BaseModel):
    blacklistedInEUAllowed: bool
    includedCarrierCodes: list[str]

class CabinRestriction(BaseModel):
    cabin: CabinType
    coverage: str = "MOST_SEGMENTS"
    originDestinationIds: list[str]

class ConnectionRestriction(BaseModel):
    airportChangeAllowed: bool
    technicalStopsAllowed: bool

class FlightFilters(BaseModel):
    crossBorderAllowed: bool = True
    moreOvernightsAllowed: bool = True
    returnToDepartureAirport: bool = True
    railSegmentAllowed: bool = True
    busSegmentAllowed: bool = True
    carrierRestrictions: Optional[CarrierRestrictions] = None
    cabinRestrictions: List[CabinRestriction] = Field(default_factory=list)
    connectionRestriction: Optional[ConnectionRestriction] = None

class AdditionalInformation(BaseModel):
    chargeableCheckedBags: bool
    brandedFares: bool
    fareRules: bool

class PricingOptions(BaseModel):
    includedCheckedBagsOnly: bool

class SearchCriteria(BaseModel):
    excludeAllotments: bool
    addOneWayOffers: bool
    maxFlightOffers: int
    allowAlternativeFareOptions: bool
    oneFlightOfferPerDay: bool
    additionalInformation: AdditionalInformation
    pricingOptions: PricingOptions
    flightFilters: FlightFilters  # ← now 100% safe

class DepartureDateTimeRange(BaseModel):
    date: str
    time: str = "00:00:00"

class OriginDestination(BaseModel):
    id: str
    originLocationCode: str
    destinationLocationCode: str
    departureDateTimeRange: DepartureDateTimeRange

# Keep all your other models exactly as they are below this line
# (no changes needed — they don't depend on anything above)
class FlightSearchRequestPost(BaseModel):
    currencyCode: str = "EUR"
    originDestinations: List[OriginDestination]
    travelers: List[dict]
    sources: List[str] = ["GDS"]
    searchCriteria: SearchCriteria

# Move these NESTED MODELS UP HERE (before FlightOffer)
class Location(BaseModel):
    iataCode: str
    terminal: str
    at: str

class Aircraft(BaseModel):
    code: str

class Operating(BaseModel):
    carrierCode: str

class Segment(BaseModel):
    departure: Location
    arrival: Location
    carrierCode: str
    number: str
    aircraft: Aircraft
    operating: Operating
    duration: str
    id: str
    numberOfStops: int
    blacklistedInEU: bool

class Itinerary(BaseModel):
    duration: str
    segments: List[Segment]  # No forward ref needed now

class Fee(BaseModel):
    amount: str
    type: str

class AdditionalService(BaseModel):
    amount: str
    type: str

class Price(BaseModel):
    currency: str
    total: str
    base: str
    fees: List[Fee]
    grandTotal: str
    additionalServices: List[AdditionalService]

class TravelerPrice(BaseModel):
    currency: str
    total: str
    base: str

class Bags(BaseModel):
    quantity: int

class AmenityProvider(BaseModel):
    name: str

class Amenity(BaseModel):
    description: str
    isChargeable: bool
    amenityType: str
    amenityProvider: AmenityProvider

class FareDetailsBySegment(BaseModel):
    segmentId: str
    cabin: str
    fareBasis: str
    brandedFare: str
    brandedFareLabel: str
    class_: str = Field(..., alias="class")  # Using Field and alias to handle 'class' keyword
    includedCheckedBags: Bags
    includedCabinBags: Bags
    amenities: List[Amenity]

class TravelerPricing(BaseModel):
    travelerId: str
    fareOption: str
    travelerType: str
    price: TravelerPrice
    fareDetailsBySegment: List[FareDetailsBySegment]

## The main request body model:
class AmadeusFlightSearchRequest(BaseModel):
    currencyCode: str = Field(min_length=3, max_length=3)
    originDestinations: list[OriginDestination]
    travelers: list[Traveler]
    sources: list[str]
    searchCriteria: SearchCriteria


# Now FlightOffer is safe (Itinerary exists)
class FlightOffer(BaseModel):
    type: str
    id: str
    source: str
    instantTicketingRequired: bool
    nonHomogeneous: bool
    oneWay: bool
    isUpsellOffer: bool
    lastTicketingDate: str
    lastTicketingDateTime: Optional[str] = None
    numberOfBookableSeats: int
    itineraries: List[Itinerary]  # ← now valid!
    price: Price
    pricingOptions: PricingOptions
    validatingAirlineCodes: list[str]
    travelerPricings: list[TravelerPricing]
    totalPrice: Optional[str] = None
    totalPriceBase: Optional[str] = None
    fareType: Optional[str] = None
    class Config:
        extra = "allow"

class FlightSearchResponse(BaseModel):
    data: list[FlightOffer]
    dictionaries: Optional[dict[str, Any]] = None
    meta: Optional[dict[str, Any]] = None

class FlightPricingResponse(BaseModel):
    data: Optional[dict[str, Any]] = None
    result: Optional[dict[str, Any]] = None
    meta: Optional[dict[str, Any]] = None

class FlightOffersPricingRequest(BaseModel):
    data: dict[str, Any]
    class Config:
        extra = "allow"

class Phone(BaseModel):
    """
    Represents a phone number with device type, country code, and number.
    """
    deviceType: str
    countryCallingCode: str
    number: str

class Contact(BaseModel):
    """
    Represents a person's contact information, including email and a list of phones.
    """
    emailAddress: str
    phones: list[Phone]

class Name(BaseModel):
    """
    Represents a person's first and last name.
    """
    firstName: str
    lastName: str

class Document(BaseModel):
    """
    Represents a travel document like a passport, including issuance and expiry details.
    """
    documentType: str
    birthPlace: str
    issuanceLocation: str
    issuanceDate: str
    number: str
    expiryDate: str
    issuanceCountry: str
    validityCountry: str
    nationality: str
    holder: bool

# Root Model
class FlightOfferRequest(BaseModel):
    type: str = "flight-offer"
    id: str
    source: str
    instantTicketingRequired: bool
    nonHomogeneous: bool
    oneWay: bool
    isUpsellOffer: bool
    lastTicketingDate: str
    lastTicketingDateTime: str
    numberOfBookableSeats: int
    itineraries: list[Itinerary]
    price: Price
    pricingOptions: PricingOptions
    validatingAirlineCodes: list[str]
    travelerPricings: list[TravelerPricing]
















