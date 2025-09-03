from .chemical_industry_parser import ChemIndustryNewsParser
from .construction_parser import LarDevNewsParser
from .energy_parser import EnergoNewsParser
from .food_parser import FoodParser
from .mechanical_engineering_parser import MashinostroenieNewsParser
from .metalinfo_parser import MetalInfoParser
from .oilgas_parser import OilGasParser
from .transport_parser import TransportNewsParser
from .automatic_parser import ITAutomationNewsParser

# Список доступных парсеров
PARSERS = [
    ChemIndustryNewsParser,
    EnergoNewsParser,
    FoodParser,
    LarDevNewsParser,
    MashinostroenieNewsParser,
    MetalInfoParser,
    OilGasParser,
    TransportNewsParser,
    ITAutomationNewsParser,
]

__all__ = ["PARSERS"]
