from pydantic import BaseModel
from typing import List

class OutputJsonForImage(BaseModel):
    # Define the fields for each item
    image: str
    description: str

class OutputJson(BaseModel):
    items: List[OutputJsonForImage]