import json
import urllib.request
import urllib.error
import urllib.parse


def lambda_handler(event, context):
    """
    Lambda que consulta puntos de carga eléctrica desde OpenChargeMap.
    Parámetros via query string:
      - lat:        latitud (requerido)
      - lon:        longitud (requerido)
      - maxresults: número máximo de resultados (default: 30)
      - distance:   radio en km (default: 10)
    """

    if event.get("httpMethod") == "OPTIONS":
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type"
            },
            "body": ""
        }

    params     = event.get("queryStringParameters") or {}
    lat        = params.get("lat")
    lon        = params.get("lon")
    maxresults = params.get("maxresults", "30")
    distance   = params.get("distance", "10")

    if not lat or not lon:
        return {
            "statusCode": 400,
            "headers": {"Access-Control-Allow-Origin": "*", "Content-Type": "application/json"},
            "body": json.dumps({"error": "Parámetros 'lat' y 'lon' son requeridos."})
        }

    query = urllib.parse.urlencode({
        "output":       "json",
        "latitude":     lat,
        "longitude":    lon,
        "distance":     distance,
        "distanceunit": "KM",
        "maxresults":   maxresults,
        "key":          "0c9569df-a77b-42da-81c9-bd522b66d2a4"
    })

    url = f"https://api.openchargemap.io/v3/poi/?{query}"

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "EVChargeLambda/1.0"})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type"
            },
            "body": json.dumps({
                "message":       "Consulta exitosa",
                "latitude":      lat,
                "longitude":     lon,
                "distance_km":   distance,
                "total_results": len(data),
                "data":          data
            })
        }

    except urllib.error.HTTPError as e:
        return {
            "statusCode": e.code,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": f"HTTP Error: {e.reason}"})
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": str(e)})
        }