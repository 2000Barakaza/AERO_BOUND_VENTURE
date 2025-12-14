import os
import logging
from amadeus import Client, ResponseError, Location
from amadeus.client.errors import ClientError as AmadeusClientError
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.DEBUG)

class AmadeusFlightService:
    def __init__(self):
        self.api_key, self.api_secret = self.get_amadeus_credentials()
        self.amadeus = Client(client_id=self.api_key, client_secret=self.api_secret)

    def get_amadeus_credentials(self) -> tuple[str, str]:
        api_key = os.getenv("AMADEUS_CLIENT_ID")
        api_secret = os.getenv("AMADEUS_CLIENT_SECRET")
        if not api_key or not api_secret:
            raise ValueError("Amadeus API credentials not set in .env")
        return api_key, api_secret

    def confirm_price(self, request_body: dict):
        try:
            wrapped = {
                "data": {
                    "type": "flight-offers-pricing",
                    "flightOffers": [request_body]
                }
            }
            response = self.amadeus.shopping.flight_offers.pricing.post(wrapped)
            return response.data["flightOffers"]
        except ResponseError as error:
            logging.error(f"Amadeus pricing error: {error}")
            raise

    def _clean_search_payload(self, payload: dict) -> dict:
        """
        Remove fields that cause 400 errors:
        - returnToDepartureAirport (single-destination)
        - busSegmentAllowed / railSegmentAllowed for GDS
        - exact departure time
        """
        payload = payload.copy()
        sc = payload.get("searchCriteria", {})
        ff = sc.get("flightFilters", {})
        # Remove returnToDepartureAirport if present
        ff.pop("returnToDepartureAirport", None)
        # Remove bus/rail if GDS
        if "sources" in payload and "GDS" in payload["sources"]:
            ff.pop("busSegmentAllowed", None)
            ff.pop("railSegmentAllowed", None)
        # Remove exact time from originDestinations
        for od in payload.get("originDestinations", []):
            dt = od.get("departureDateTimeRange", {})
            dt.pop("time", None)
        sc["flightFilters"] = ff
        payload["searchCriteria"] = sc
        return payload

    def search_flights(self, request_body: dict) -> dict:
        cleaned_payload = self._clean_search_payload(request_body)
        logging.debug("Amadeus request payload: %s", cleaned_payload)
        # Try a progressive fallback strategy when Amadeus reports parameter combination errors
        attempts = []
        payload = cleaned_payload.copy()
        def try_post(p: dict):
            logging.debug("Attempting Amadeus search with payload: %s", p)
            response = self.amadeus.shopping.flight_offers_search.post(p)
            return getattr(response, "data", response)

        # sequence of payload transformation functions to simplify the request
        def remove_cabin_restrictions(p: dict):
            p = p.copy()
            sc = p.get("searchCriteria", {})
            ff = sc.get("flightFilters", {})
            ff.pop("cabinRestrictions", None)
            sc["flightFilters"] = ff
            p["searchCriteria"] = sc
            return p

        def remove_carrier_restrictions(p: dict):
            p = p.copy()
            sc = p.get("searchCriteria", {})
            ff = sc.get("flightFilters", {})
            ff.pop("carrierRestrictions", None)
            sc["flightFilters"] = ff
            p["searchCriteria"] = sc
            return p

        def clear_flight_filters(p: dict):
            p = p.copy()
            sc = p.get("searchCriteria", {})
            sc["flightFilters"] = {}
            p["searchCriteria"] = sc
            return p

        def minimal_payload(p: dict):
            # keep only required minimal fields
            first_od = p.get("originDestinations", [{}])[0]
            minimal = {
                "currencyCode": p.get("currencyCode", "EUR"),
                "originDestinations": [{
                    "id": first_od.get("id", "1"),
                    "originLocationCode": first_od.get("originLocationCode"),
                    "destinationLocationCode": first_od.get("destinationLocationCode"),
                    "departureDateTimeRange": {"date": first_od.get("departureDateTimeRange", {}).get("date")}
                }],
                "travelers": p.get("travelers", [{"id": "1", "travelerType": "ADULT"}]),
                "sources": p.get("sources", ["GDS"]),
                "searchCriteria": {
                    "maxFlightOffers": 10,
                    "additionalInformation": {"chargeableCheckedBags": True, "brandedFares": True},
                }
            }
            return minimal

        transformers = [
            lambda x: x,  # original cleaned
            remove_cabin_restrictions,
            remove_carrier_restrictions,
            clear_flight_filters,
            minimal_payload,
        ]

        last_exception = None
        for transform in transformers:
            attempt_payload = transform(payload.copy())
            attempts.append(attempt_payload)
            try:
                data = try_post(attempt_payload)
                logging.debug(">>> RAW RESPONSE: %s", data)
                return data
            except (ResponseError, AmadeusClientError) as api_error:
                body = getattr(getattr(api_error, "response", None), "body", None)
                logging.error("Flight search attempt failed: %s | body: %s", api_error, body)
                # if it's the parameter combination error (2668), continue to next simpler payload
                try:
                    errors = body.get("errors", []) if isinstance(body, dict) else []
                    codes = [e.get("code") for e in errors if isinstance(e, dict)]
                except Exception:
                    codes = []
                last_exception = api_error
                if 2668 in codes:
                    logging.info("Amadeus returned 2668; retrying with simpler payload")
                    continue
                else:
                    # other upstream errors should propagate to the router so it can
                    # convert upstream 4xx/5xx into a 502 for the client.
                    logging.error("Non-2668 Amadeus error; re-raising to caller: %s | body: %s", api_error, body)
                    raise api_error
            except Exception as exc:
                logging.exception("Unexpected error during Amadeus search: %s", exc)
                last_exception = exc
        # if we exhausted attempts, raise final error with context
        raise Exception(f"Amadeus search failed after retries. Last error: {last_exception}")

# instantiate for use
amadeus_flight_service = AmadeusFlightService()







