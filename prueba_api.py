import json
import urllib.request
import urllib.parse

URL = "https://www.chedraui.com.mx/api/catalog_system/pub/products/search"

parametros = urllib.parse.urlencode({
    "fq": "C:140401",
    "_from": 0,
    "_to": 9
})

request = urllib.request.Request(
    f"{URL}?{parametros}",
    headers={
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    }
)

try:
    with urllib.request.urlopen(request, timeout=40) as response:
        productos = json.loads(response.read().decode("utf-8"))

    print("PRODUCTOS DEVUELTOS:", len(productos))

    for producto in productos:
        print("-------------------------")
        print("NOMBRE:", producto.get("productName"))
        print("ID:", producto.get("productId"))

except Exception as error:
    print("ERROR:", error)
