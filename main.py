
import json
import urllib.request
import urllib.parse

BASE_URL = "https://www.chedraui.com.mx/api/catalog_system/pub/products/search"

def consultar_chedraui():
    parametros = {
        "ft": "mochila",
        "_from": "0",
        "_to": "9"
    }

    url = BASE_URL + "?" + urllib.parse.urlencode(parametros)

    solicitud = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json"
        }
    )

    with urllib.request.urlopen(solicitud, timeout=30) as respuesta:
        productos = json.loads(respuesta.read().decode("utf-8"))

    print("================================")
    print("       CHEDRAUI RADAR")
    print("================================")
    print(f"Productos encontrados: {len(productos)}")

    for producto in productos:
        nombre = producto.get("productName", "Sin nombre")
        enlace = producto.get("link", "")

        print("\nPRODUCTO:", nombre)

        for item in producto.get("items", []):
            print("UPC:", item.get("ean", "No disponible"))

            for vendedor in item.get("sellers", []):
                nombre_vendedor = vendedor.get("sellerName", "")
                oferta = vendedor.get("commertialOffer", {})

                if nombre_vendedor.lower() != "chedraui":
                    continue

                print("Precio:", oferta.get("Price", 0))
                print("Precio lista:", oferta.get("ListPrice", 0))
                print("Existencias:", oferta.get("AvailableQuantity", 0))
                print("Disponible:", oferta.get("IsAvailable", False))

        print("Enlace:", enlace)

if __name__ == "__main__":
    try:
        consultar_chedraui()
    except Exception as error:
        print("ERROR:", error)
