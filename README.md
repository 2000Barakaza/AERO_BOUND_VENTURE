Backend README
----------------

Environment variables
- `AMADEUS_API_KEY` : Your Amadeus API key (client_id)
- `AMADEUS_API_SECRET` : Your Amadeus API secret (client_secret)

Usage
- The project reads Amadeus credentials from environment variables (via `python-dotenv`).

Upselling endpoint
- POST `/shopping/flight-offers/upselling` accepts a JSON body compatible with Amadeus
	Flight Offers Upselling API and forwards it to Amadeus. Example request body:

```json
{
	"data": {
		"type": "flight-offers-upselling",
		"flightOffers": [ /* flight offer objects */ ]
	}
}
```

Notes
- Make sure to set `AMADEUS_API_KEY` and `AMADEUS_API_SECRET` in your environment or a `.env` file
	at the project root before running the backend.
