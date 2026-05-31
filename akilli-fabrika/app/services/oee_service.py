"""OEE servis katmanı."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.analytics.oee_calculator import OEECalculator
from app.models.machine import Machine
from app.repositories.production_repository import ProductionRepository
from app.schemas.oee import OEEMachineItem, OEEMetrics, OEEPeriodItem, OEEResponse


class OEEService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ProductionRepository(db)
        self.calculator = OEECalculator()

    def get_oee_analysis(
        self,
        start_date: datetime,
        end_date: datetime,
        machine_id: int | None = None,
        vardiya: str | None = None,
    ) -> OEEResponse:
        df = self.repo.to_dataframe(start_date, end_date, machine_id, vardiya)
        summary_result = self.calculator.calculate_from_dataframe(df)

        summary = OEEMetrics(
            kullanilabilirlik=summary_result.kullanilabilirlik,
            performans=summary_result.performans,
            kalite=summary_result.kalite,
            oee=summary_result.oee,
        )

        daily_df = self.calculator.calculate_by_period(df, "daily")
        weekly_df = self.calculator.calculate_by_period(df, "weekly")
        monthly_df = self.calculator.calculate_by_period(df, "monthly")
        machine_df = self.calculator.calculate_by_machine(df)

        machines = {m.id: m for m in self.db.query(Machine).all()}

        return OEEResponse(
            period_type="all",
            summary=summary,
            daily=self._to_period_items(daily_df),
            weekly=self._to_period_items(weekly_df),
            monthly=self._to_period_items(monthly_df),
            by_machine=self._to_machine_items(machine_df, machines),
        )

    @staticmethod
    def _to_period_items(df) -> list[OEEPeriodItem]:
        if df.empty:
            return []
        return [
            OEEPeriodItem(
                period=row["period"],
                metrics=OEEMetrics(
                    kullanilabilirlik=row["kullanilabilirlik"],
                    performans=row["performans"],
                    kalite=row["kalite"],
                    oee=row["oee"],
                ),
            )
            for _, row in df.iterrows()
        ]

    @staticmethod
    def _to_machine_items(df, machines: dict) -> list[OEEMachineItem]:
        if df.empty:
            return []
        items = []
        for _, row in df.iterrows():
            machine = next(
                (m for m in machines.values() if m.machine_code == row["machine_code"]),
                None,
            )
            items.append(
                OEEMachineItem(
                    machine_code=row["machine_code"],
                    machine_name=machine.name if machine else row["machine_code"],
                    metrics=OEEMetrics(
                        kullanilabilirlik=row["kullanilabilirlik"],
                        performans=row["performans"],
                        kalite=row["kalite"],
                        oee=row["oee"],
                    ),
                )
            )
        return items
