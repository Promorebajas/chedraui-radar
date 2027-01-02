
import json
import urllib.request

URL = (
    "https://www.chedraui.com.mx/api/catalog_system/pub/"
    "products/search?_from=0&_to=49"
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

    print(f"Productos revisados: {len(products)}")

    offers_found = 0

    for product in products:
        for item in product.get("items", []):

            ean = item.get("ean", "No disponible")

            for seller in item.get("sellers", []):
                offer = seller.get("commertialOffer", {})

                price = offer.get("Price", 0)
                list_price = offer.get("ListPrice", 0)

                # Solo detectar productos con descuento real
                if price <= 0 or list_price <= 0:
                    continue

                if price >= list_price:
                    continue

                discount = ((list_price - price) / list_price) * 100

                offers_found += 1

                print("\n==============================")
                print("OFERTA DETECTADA")
                print("PRODUCTO:", product.get("productName"))
                print("UPC/EAN:", ean)
                print(f"PRECIO ANTERIOR: ${list_price:.2f}")
                print(f"PRECIO ACTUAL: ${price:.2f}")
                print(f"DESCUENTO: {discount:.1f}%")
                print("VENDEDOR:", seller.get("sellerName"))
                print("DISPONIBLE:", offer.get("IsAvailable"))
                print("EXISTENCIAS PUBLICADAS:",
                      offer.get("AvailableQuantity"))

    print("\n==============================")
    print("RESUMEN")
    print("Productos revisados:", len(products))
    print("Ofertas detectadas:", offers_found)
    print("PRUEBA FINALIZADA")


if __name__ == "__main__":
    main()
