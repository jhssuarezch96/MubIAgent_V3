from dataclasses import dataclass

@dataclass
class ClientData:
    name: str
    company: str = ""

@dataclass
class QuoteRequest:
    products: list
    discount: int
    country: str
    incoterm: str