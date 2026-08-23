# schemas.py
from pydantic import BaseModel, HttpUrl
from typing import List, Optional

# Modelo padrão para 1 Produto
class ProdutoPadrao(BaseModel):
    title: str
    seller: str
    manufacturer: str
    source: HttpUrl  # Valida automaticamente se é uma URL válida
    current_price: float
    old_price: Optional[float] = None
    pix_price: float
    max_parcels: str
    discount: float
    stock: int
    rating: float
    ratingCount: int
    available: bool
    img_link: HttpUrl 
    cupoum: Optional[str]
    free_shipping: bool
    

# Modelo padrão para a Resposta da API
class RespostaPesquisa(BaseModel):
    status: str
    loja: str
    termo: str
    total: int
    dados: List[ProdutoPadrao] # Lista tipada com os produtos