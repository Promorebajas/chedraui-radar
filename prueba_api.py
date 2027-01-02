import json
import urllib.request

URL = (
    "https://www.chedraui.com.mx/api/catalog_system/"
    "pub/products/search?_from=0&_to=9"
)

request = urllib.request.Request(
    URL,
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
        print("PRODUCTO:", producto.get("productName"))
        print("ID:", producto.get("productId"))

except Exception as error:
    print("ERROR:", error)
