from fastapi import FastAPI, HTTPException, Query, Path
from service.products import get_all_products
from schema.product import Product
app = FastAPI()


@app.get("/")
def root():
    return {"message": "Welcome to FastAPI"}


@app.get("/products")
def list_products(
    name: str | None = Query(
        default=None,
        min_length=1,
        max_length=50,
        description="Search by product name",
        example="energy 3pcs"
    ),
    sort_by_price: bool = Query(
        default=False,
        description="Sort products by price"
    ),
    order: str = Query(
        default="asc",
        description="Sort order: asc or desc"
    ),
    limit: int = Query(
        default=10,
        ge=1,
        le=100
    ),
    offset: int = Query(
        default=0,
        ge=0
    )
):
    products = get_all_products()

    if name:
        products = [
            p for p in products
            if name.lower() in p["name"].lower()
        ]

    if sort_by_price:
        products = sorted(
            products,
            key=lambda p: p["price"],
            reverse=(order == "desc")
        )

    total = len(products)
    products = products[offset:offset + limit]

    return {
        "total": total,
        "items": products
    }

@app.get("/products/{product_id}")
def get_product_by_id(product_id: str = Path(..., min_length=36, max_length=36, description="UUID of product", example="123e4567-e89b-12d3-a456-426614174000")):
    products = get_all_products()
    for product in products:
        if product["id"] == product_id:
            return product
    else:
        raise HTTPException(status_code=404, detail="Product not found")

@app.post("/products",status_code=201)
def create_product(product: Product):
   
   return product.model_dump(mode="json")



