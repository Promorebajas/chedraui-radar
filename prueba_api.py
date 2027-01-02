
import json
import time
import urllib.request
import urllib.error

BASE_URL = (
    "https://www.chedraui.com.mx/api/catalog_system/pub/"
    "products/search"
)

BLOQUE = 50
PAUSA = 1


def consultar_productos(inicio, fin):
    url = f"{BASE_URL}?_from={inicio}&_to={fin}"

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json"
        }
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    print("================================")
    print("CHEDRAUI RADAR")
    print("Buscando ofertas nacionales...")
    print("================================")

    inicio = 0
    total_revisados = 0
    ofertas_encontradas = 0

    while True:
        fin = inicio + BLOQUE - 1

        print(f"\nConsultando productos {inicio} al {fin}...")

        try:
            products = consultar_productos(inicio, fin)

        except urllib.error.HTTPError as error:
            print(f"Error HTTP: {error.code}")
            break

        except Exception as error:
            print(f"Error de consulta: {error}")
            break

        if not products:
            print("No hay más productos.")
            break

        total_revisados += len(products)

        for product in products:
            for item in product.get("items", []):
                ean = item.get("ean", "No disponible")

                for seller in item.get("sellers", []):
                    offer = seller.get("commertialOffer", {})

                    price = offer.get("Price", 0)
                    list_price = offer.get("ListPrice", 0)

                    if price <= 0 or list_price <= 0:
                        continue

                    if price >= list_price:
                        continue

                    discount = (
                        (list_price - price) / list_price
                    ) * 100

                    ofertas_encontradas += 1

                    print("\n==============================")
                    print("🟢 OFERTA DETECTADA")
                    print("PRODUCTO:", product.get("productName"))
                    print("UPC/EAN:", ean)
                    print(f"PRECIO ANTERIOR: ${list_price:.2f}")
                    print(f"PRECIO ACTUAL: ${price:.2f}")
                    print(f"DESCUENTO: {discount:.1f}%")
                    print("VENDEDOR:", seller.get("sellerName"))

        print("Productos revisados hasta ahora:", total_revisados)

        if len(products) < BLOQUE:
            print("Se llegó al final del catálogo disponible.")
            break

        inicio += BLOQUE
        time.sleep(PAUSA)

    print("\n================================")
    print("RESUMEN FINAL")
    print("PRODUCTOS REVISADOS:", total_revisados)
    print("OFERTAS DETECTADAS:", ofertas_encontradas)
    print("RADAR FINALIZADO")
    print("================================")


if __name__ == "__main__":
    main()
