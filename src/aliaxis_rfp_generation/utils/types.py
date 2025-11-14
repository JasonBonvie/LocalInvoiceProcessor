from pydantic import BaseModel


class SemanticAnalysis(BaseModel):
    product_name: str
    technical_specifications: str
    requirements: str
    context: str
