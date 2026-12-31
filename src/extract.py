import logging

import requests

citiesls = [
    "Athens",
    "Thessaloniki",
    "Patras",
    "Heraklion",
    "Larissa",
    "Kavala"
]

latitude = [
    37.9838,
    40.6401,
    38.2466,
    35.3387,
    39.6390,
    40.9396
]

longitude = [
    23.7275,
    22.9444,
    21.7346,
    25.1442,
    22.4191,
    24.4069
]

cities = {}
for i in range(6):
    cities[citiesls[i]] = {
        "latitude": latitude[i],
        "longitude": longitude[i]
    }

logger = logging.getLogger(__name__)

logger.info("Table created...")

url = "https://api.open-meteo.com/v1/forecast"

def extract_w(weather_date):

    all_data = []
    #yesterday = date.today() - timedelta(days=1)

    logger.info("Starting data extraction from api...")
    
    try:
        for city, coordinates in cities.items():
            
            lat = coordinates["latitude"]
            lon = coordinates["longitude"]

            params = {
                "latitude": lat,
                "longitude": lon,
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max,weather_code",
                "timezone": "Europe/Athens",
                "start_date": weather_date, #yesterday
                "end_date": weather_date  #yesterday
            }

            response = requests.get(url,params=params,timeout=30)
            response.raise_for_status()

            data = response.json()
            all_data.append({"city":city,"payload":data})

        logger.info("Data extracted successfully.")
        logger.info(f"All 6 Cities extracted: {len(all_data)}")

        return all_data

    except requests.exceptions.HTTPError:
        logger.error("API returned an HTTP error")
        raise

    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        raise