"""API route paketi."""

from app.api.routes import downtime, insights, machines, oee, predictive_maintenance, production, quality

__all__ = [
    "oee",
    "production",
    "downtime",
    "quality",
    "machines",
    "predictive_maintenance",
    "insights",
]
