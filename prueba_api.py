
import json
import urllib.request

URL = (
    "https://www.chedraui.com.mx/api/catalog_system/pub/"
    "products/search?ft=mochila&_from=0&_to=49"
)

def main():
    print("Conectando con Chedraui...")

    request = urllib.request.Request(
        URL,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json"
        }
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        products = json.loads(response.read().decode("utf-8"))

    print(f"\nProductos encontrados: {len(products)}")

    for product in products:
        print("\n------------------------------")
        print("PRODUCTO:", product.get("productName"))

        for item in product.get("items", []):
            print("UPC/EAN:", item.get("ean", "No disponible"))

            for seller in item.get("sellers", []):
                offer = seller.get("commertialOffer", {})

                price = offer.get("Price", 0)
                list_price = offer.get("ListPrice", 0)
                quantity = offer.get("AvailableQuantity", 0)

                print("Vendedor:", seller.get("sellerName"))
                print("Precio:", price)
                print("Precio anterior:", list_price)
                print("Existencias publicadas:", quantity)
                print("Disponible:", offer.get("IsAvailable"))

    print("\nPRUEBA FINALIZADA")

if __name__ == "__main__":
    main()
