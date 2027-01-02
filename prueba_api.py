
import json
import time
import urllib.request
import urllib.error
import urllib.parse

BASE_URL = "https://www.chedraui.com.mx"
TREE_URL = BASE_URL + "/api/catalog_system/pub/category/tree/3"
SEARCH_URL = BASE_URL + "/api/catalog_system/pub/products/search"

BLOQUE = 50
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


def obtener_categorias():
    print("Obteniendo categorías de Chedraui...")

    categorias = consultar_json(TREE_URL)
    hojas = []

    def recorrer(nodos):
        for categoria in nodos:
            hijos = categoria.get("children", [])

            if hijos:
                recorrer(hijos)
            else:
                if categoria.get("id"):
                    hojas.append({
                        "id": categoria["id"],
                        "nombre": categoria.get("name", "Sin nombre")
                    })

    recorrer(categorias)

    print("Subcategorías encontradas:", len(hojas))
    return hojas


def consultar_categoria(categoria):
    inicio = 0

    while True:
        fin = inicio + BLOQUE - 1

        parametros = urllib.parse.urlencode({
            "_from": inicio,
            "_to": fin,
            "fq": f"C:{categoria['id']}"
        })

        url = f"{SEARCH_URL}?{parametros}"

        try:
            productos = consultar_json(url)

        except urllib.error.HTTPError as error:
            print(
                f"Error HTTP {error.code} en "
                f"{categoria['nombre']}, desde {inicio}"
            )
            break

        except Exception as error:
            print("Error:", error)
            break

        if not productos:
            break

        yield productos

        if len(productos) < BLOQUE:
            break

        inicio += BLOQUE
        time.sleep(PAUSA)


def main():
    print("================================")
    print("       CHEDRAUI RADAR")
    print("================================")

    categorias = obtener_categorias()

    productos_vistos = set()
    ofertas = {}

    total_consultados = 0

    for numero, categoria in enumerate(categorias, 1):
        print(
            f"\n[{numero}/{len(categorias)}] "
            f"Revisando: {categoria['nombre']}"
        )

        for productos in consultar_categoria(categoria):

            for product in productos:
                product_id = str(product.get("productId", ""))

                if not product_id or product_id in productos_vistos:
                    continue

                productos_vistos.add(product_id)
                total_consultados += 1

                for item in product.get("items", []):
                    for seller in item.get("sellers", []):
                        offer = seller.get("commertialOffer", {})

                        price = offer.get("Price", 0)
                        list_price = offer.get("ListPrice", 0)

                        if price <= 0 or list_price <= price:
                            continue

                        discount = (
                            (list_price - price) / list_price
                        ) * 100

                        clave = f"{product_id}-{item.get('itemId')}"

                        ofertas[clave] = {
                            "producto": product.get("productName"),
                            "ean": item.get("ean", "No disponible"),
                            "precio": price,
                            "anterior": list_price,
                            "descuento": discount,
                            "vendedor": seller.get("sellerName"),
                            "url": product.get("link")
                        }

            time.sleep(PAUSA)

    print("\n================================")
    print("       OFERTAS DETECTADAS")
    print("================================")

    for oferta in ofertas.values():
        print("\n------------------------------")
        print("PRODUCTO:", oferta["producto"])
        print("EAN:", oferta["ean"])
        print(f"PRECIO ACTUAL: ${oferta['precio']:.2f}")
        print(f"PRECIO ANTERIOR: ${oferta['anterior']:.2f}")
        print(f"DESCUENTO: {oferta['descuento']:.1f}%")
        print("VENDEDOR:", oferta["vendedor"])
        print("ENLACE:", oferta["url"])

    print("\n================================")
    print("RESUMEN FINAL")
    print("PRODUCTOS ÚNICOS REVISADOS:", total_consultados)
    print("OFERTAS DETECTADAS:", len(ofertas))
    print("RADAR FINALIZADO")
    print("================================")


if __name__ == "__main__":
    main()
