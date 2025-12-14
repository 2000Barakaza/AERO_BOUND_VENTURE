from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import users, flights  # Add payments if needed
from backend.crud.database import init_db
from dotenv import load_dotenv
import os

load_dotenv()



app = FastAPI(
    title="Aero Bound Venture API",
    description="API for flight booking and user management",
    version="1.0.0"
)
app.include_router(flights.router)
# Enable CORS for frontend integration (improve security by specifying origins)
origins = os.getenv("CORS_ORIGINS", "http://localhost,http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()  # Remove await if init_db is synchronous; make async if needed
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(flights.router, prefix="/flights", tags=["flights"])
# app.include_router(payments.router, prefix="/payments", tags=["payments"])

@app.get("/", tags=["root"])
def hello():
    return {"message": "Flight Booking API - Welcome!"}

@app.get("/health", tags=["root"])
def health_check():
    return {"status": "healthy"}








###----------- EXAMPLE FLIGHT SEARCH REQUEST BODY -----------####


#{
#  "currencyCode": "USD",
#  "originDestinations": [
#    {
#      "id": "1",
#      "originLocationCode": "JFK",
#      "destinationLocationCode": "LHR",
#      "departureDateTimeRange": {
#        "date": "2026-06-15",
#        "time": "00:00:00"
#      }
#    }
#  ],
#  "travelers": [
#    {
#      "id": "1",
#      "travelerType": "ADULT"
#    }
#  ],
#  "sources": ["GDS"],
#  "searchCriteria": {
#    "excludeAllotments": false,
#    "addOneWayOffers": false,
#    "maxFlightOffers": 10,
#    "allowAlternativeFareOptions": false,
#    "oneFlightOfferPerDay": false,
#    "additionalInformation": {
#      "chargeableCheckedBags": true,
#      "brandedFares": true,
#      "fareRules": true
#    },
#    "pricingOptions": {
#      "includedCheckedBagsOnly": true
#    },
#    "flightFilters": {
#      "crossBorderAllowed": true,
#      "moreOvernightsAllowed": true,
#      "returnToDepartureAirport": true,
#      "railSegmentAllowed": true,
#      "busSegmentAllowed": true,
#      "carrierRestrictions": {
#        "blacklistedInEUAllowed": true,
#        "includedCarrierCodes": ["AA"]
#      },
#      "cabinRestrictions": [],
#      "connectionRestriction": {
#        "airportChangeAllowed": true,
#        "technicalStopsAllowed": true
#      }
#    }
#  }
#}







