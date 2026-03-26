from catalog.product_db import ProductDB


class QuoteEngine:

    def __init__(self):
        self.db = ProductDB()


    def build(self, products, discount, country):

        # Si llega como DataFrame convertir a lista de diccionarios
        if hasattr(products, "to_dict"):
            products = products.to_dict("records")

        items = []

        for p in products:

            # -------------------------
            # CÓDIGO Y CANTIDAD
            # -------------------------

            codigo = p.get("codigo") or ""
            cantidad = p.get("cantidad", 1)

            if not codigo:
                continue

            # -------------------------
            # BUSCAR PRODUCTO EN CATÁLOGO
            # -------------------------

            product = self.db.get_product(codigo)

            if not product:
                continue

            descripcion = product.get("descripcion", "")
            modelo = product.get("modelo", "")

            # -------------------------
            # SELECCIÓN DE PRECIO SEGÚN PAÍS
            # -------------------------

            if country == "Colombia":
                precio = product.get("cop", 0)

            else:
                precio = product.get("usd", 0)

            # -------------------------
            # DESCUENTO
            # -------------------------

            precio_descuento = precio * (1 - discount / 100)
            total = round(precio_descuento * cantidad)

            # -------------------------
            # TOTAL
            # -------------------------

            total = precio_descuento * cantidad

            # -------------------------
            # ITEM FINAL
            # -------------------------

            item = {
                "codigo": codigo,
                "url": product.get("url",""),
                "descripcion": descripcion if descripcion else modelo,
                "cantidad": cantidad,
                "precio_unitario": precio,
                "precio_descuento": precio_descuento,
                "total": total
            }

            
        return items