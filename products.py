from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


@dataclass
class Product:
    product_id: str
    name: str
    category: str
    price: float
    stock: int


class ProductCatalog:
    def __init__(self, csv_path: Path) -> None:
        self._products = self._load(csv_path)
        self._by_id = {p.product_id: p for p in self._products}

    def _load(self, csv_path: Path) -> List[Product]:
        products: List[Product] = []
        with csv_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                products.append(
                    Product(
                        product_id=row["product_id"],
                        name=row["name"],
                        category=row["category"],
                        price=float(row["price"]),
                        stock=int(row["stock"]),
                    )
                )
        return products

    def search(self, query: str = "", limit: int = 30) -> List[Product]:
        q = query.strip().lower()
        if not q:
            return self._products[:limit]
        filtered = [
            p
            for p in self._products
            if q in p.product_id.lower() or q in p.name.lower() or q in p.category.lower()
        ]
        return filtered[:limit]

    def get_by_id(self, product_id: str) -> Optional[Product]:
        return self._by_id.get(product_id)
