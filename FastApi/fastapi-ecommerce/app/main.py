from dotenv import load_dotenv
import os
from fastapi import FastAPI, HTTPException, Query, Path, Depends, Request
from fastapi.responses import JSONResponse
from service.products import (
    add_product,
    change_product,
    get_all_products,
    remove_product,
    load_products,
)
from schema.product import Product, ProductUpdate
from uuid import UUID, uuid4
from datetime import datetime
from typing import List, Dict

app = FastAPI()

load_dotenv()  # Load environment variables from .env file


@app.middleware("http")
async def lifecycle(request: Request, call_next):
    print("Before request")
    response = await call_next(request)
    print("After request")
    return response


def common_logic():
    return {"message": "hello from common logic"}


@app.get("/", response_model=Dict)
def root(dep=Depends(common_logic)):
    DB_PATH = os.getenv("BASE_URL")
    # return {"message": "Welcome to FastAPI", "dependency": dep,"data_file_path": DB_PATH}
    return  JSONResponse(
        status_code=200,
        content={
            "message": "Welcome to FastAPI",
            "dependency": dep,
            "data_file_path": DB_PATH,
        },
    )



@app.get("/products", response_model=List[Product])
def list_products(
    dep=Depends(load_products),
    name: str | None = Query(
        default=None,
        min_length=1,
        max_length=50,
        description="Search by product name",
        example="energy 3pcs",
    ),
    sort_by_price: bool = Query(default=False, description="Sort products by price"),
    order: str = Query(default="asc", description="Sort order: asc or desc"),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    products = get_all_products()

    if name:
        products = [p for p in products if name.lower() in p["name"].lower()]

    if sort_by_price:
        products = sorted(products, key=lambda p: p["price"], reverse=(order == "desc"))

    total = len(products)
    products = products[offset : offset + limit]

    return {"total": total, "items": products}


@app.get("/products/{product_id}", response_model=Dict)
def get_product_by_id(
    product_id: str = Path(
        ...,
        min_length=36,
        max_length=36,
        description="UUID of product",
        example="123e4567-e89b-12d3-a456-426614174000",
    ),
):
    products = get_all_products()
    for product in products:
        if product["id"] == product_id:
            return product
    else:
        raise HTTPException(status_code=404, detail="Product not found")


@app.post("/products", status_code=201)
def create_product(product: Product):
    product_dict = product.model_dump(mode="json")
    product_dict["id"] = str(uuid4())
    product_dict["created_at"] = datetime.utcnow().isoformat() + "Z"
    try:
        add_product(product_dict)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return product.model_dump(mode="json")


@app.delete("/products/{product_id}")
def delete_product(product_id: UUID = Path(..., description="Product ID")):
    try:
        res = remove_product(str(product_id))
        return res
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.put("/products/{product_id}")
def update_product(
    product_id: UUID = Path(..., description="Product ID"),
    payload: ProductUpdate = ...,
):
    try:
        update_product = change_product(
            str(product_id), payload.model_dump(mode="json", exclude_unset=True)
        )
        return update_product
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
