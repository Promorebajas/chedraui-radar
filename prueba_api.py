
import json
import time
import urllib.request
import urllib.error
import urllib.parse

BASE_URL = "https://www.chedraui.com.mx"
SEARCH_URL = BASE_URL + "/api/catalog_system/pub/products/search"

BLOQUE = 50
MAX_PRODUCTOS = 2500
PAUSA = 1


def consultar_json(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json"
        }
    )

    with urllib.request.urlopen(request, timeout=40) as response:
        return json.loads(response.read().decode("utf-8"))


def consultar_catalogo():
    productos_vistos = {}
    ofertas = {}

    for inicio in range(0, MAX_PRODUCTOS, BLOQUE):
        fin = inicio + BLOQUE - 1

        parametros = urllib.parse.urlencode({
            "_from": inicio,
            "_to": fin
        })

        url = f"{SEARCH_URL}?{parametros}"

        try:
            productos = consultar_json(url)

        except urllib.error.HTTPError as error:
            print(f"Error HTTP {error.code} desde {inicio}")
            break

        except Exception as error:
            print("Error de consulta:", error)
            break

        if not productos:
            print("No hay más productos.")
            break

        for product in productos:
            product_id = str(product.get("productId", ""))

            if not product_id:
                continue

            productos_vistos[product_id] = product

            for item in product.get("items", []):
                for seller in item.get("sellers", []):
                    offer = seller.get("commertialOffer", {})

                    price = offer.get("Price", 0)
                    list_price = offer.get("ListPrice", 0)

                    if not price or not list_price:
                        continue

                    if list_price <= price:
                        continue

                    discount = (
                        (list_price - price) / list_price
                    ) * 100

                    clave = f"{product_id}-{item.get('itemId')}"

                    ofertas[clave] = {
                        "producto": product.get("productName"),
                        "ean": item.get("ean"),
                        "precio": price,
                        "anterior": list_price,
                        "descuento": discount,
                        "vendedor": seller.get("sellerName"),
                        "url": product.get("link")
                    }

        print(
            f"Revisados: {inicio + len(productos)} "
            f"| Productos únicos: {len(productos_vistos)} "
            f"| Ofertas: {len(ofertas)}"
        )

        if len(productos) < BLOQUE:
            break

        time.sleep(PAUSA)

    return productos_vistos, ofertas


def main():
    print("================================")
    print("       CHEDRAUI RADAR")
    print("================================")
    print("Iniciando escaneo nacional...")

    productos, ofertas = consultar_catalogo()

    print("\n========== OFERTAS ==========")

    for oferta in ofertas.values():
        print("\n------------------------------")
        print("PRODUCTO:", oferta["producto"])
        print("UPC/EAN:", oferta["ean"])
        print(f"PRECIO ACTUAL: ${oferta['precio']:.2f}")
        print(f"PRECIO ANTERIOR: ${oferta['anterior']:.2f}")
        print(f"DESCUENTO: {oferta['descuento']:.1f}%")
        print("VENDEDOR:", oferta["vendedor"])
        print("ENLACE:", oferta["url"])

    print("\n========== RESUMEN ==========")
    print("PRODUCTOS ÚNICOS:", len(productos))
    print("OFERTAS DETECTADAS:", len(ofertas))
    print("ESCANEO FINALIZADO")


if __name__ == "__main__":
    main()
