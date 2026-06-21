from pydantic import BaseModel, Field
from enum import Enum

class FuelType(str, Enum):
    petrol = "Petrol"
    diesel = "Diesel"
    cng = "CNG"

class SellerType(str, Enum):
    individual = "Individual"
    dealer = "Dealer"

class TransmissionType(str, Enum):
    manual = "Manual"
    automatic = "Automatic"

class CarFeatures(BaseModel):
    Car_Name: str = Field(..., example="BMW")
    Year: int = Field(..., example=2015)
    Present_Price: float = Field(..., example=5.59)
    Kms_Driven: int = Field(..., example=27000)
    Fuel_Type: FuelType
    Seller_Type: SellerType
    Transmission: TransmissionType 
    Owner: int = Field(..., ge=0, le=1, example=0, description="Number of previous owners (0 or 1)")
    
class PredictionResponse(BaseModel):
    prediction_price: float
