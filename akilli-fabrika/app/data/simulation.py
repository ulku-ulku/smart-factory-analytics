"""
Endüstriyel boya hattı üretim verisi simülasyonu.

100.000+ gerçekçi kayıt üretir.
"""

import random
from datetime import datetime, timedelta

import numpy as np
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.core.logging import get_logger
from app.models.downtime import DowntimeRecord
from app.models.machine import Machine
from app.models.maintenance import MaintenanceRecord
from app.models.operator import Operator
from app.models.production import ProductionRecord

logger = get_logger(__name__)

SHIFTS = ["Gündüz", "Akşam", "Gece"]
LINES = ["Boya Hattı A", "Boya Hattı B", "Kurutma Hattı", "Montaj Hattı"]
MACHINE_TYPES = ["Boya Robotu", "Kurutma Fırını", "Taşıma Bandı", "Kalite Kontrol"]
DOWNTIME_REASONS = [
    "Malzeme Eksikliği",
    "Operatör Değişimi",
    "Mekanik Arıza",
    "Elektrik Arızası",
    "Kalite Kontrol Bekleme",
    "Planlı Bakım",
    "Sensör Hatası",
    "Boya Değişimi",
    "Temizlik",
    "Yazılım Hatası",
]
FIRST_NAMES = ["Ahmet", "Mehmet", "Ali", "Veli", "Ayşe", "Fatma", "Zeynep", "Emre", "Can", "Deniz"]
LAST_NAMES = ["Yılmaz", "Kaya", "Demir", "Çelik", "Şahin", "Öztürk", "Arslan", "Doğan", "Aydın", "Koç"]


class ProductionDataSimulator:
    """Gerçekçi fabrika verisi üretir ve veritabanına yükler."""

    def __init__(self, db: Session, seed: int = 42) -> None:
        self.db = db
        self.rng = np.random.default_rng(seed)
        random.seed(seed)

    def run(self, record_count: int | None = None) -> dict:
        record_count = record_count or settings.simulation_record_count
        logger.info("Veri simülasyonu başlatılıyor: %d kayıt", record_count)

        machines = self._create_machines()
        operators = self._create_operators()
        self.db.flush()

        production_records = self._generate_production(machines, operators, record_count)
        downtime_records = self._generate_downtime(machines, production_records)
        maintenance_records = self._generate_maintenance(machines)

        self._bulk_insert(production_records, downtime_records, maintenance_records)

        logger.info(
            "Simülasyon tamamlandı | Üretim: %d | Duruş: %d | Bakım: %d",
            len(production_records),
            len(downtime_records),
            len(maintenance_records),
        )

        return {
            "machines": len(machines),
            "operators": len(operators),
            "production_records": len(production_records),
            "downtime_records": len(downtime_records),
            "maintenance_records": len(maintenance_records),
        }

    def _create_machines(self) -> list[Machine]:
        existing = self.db.query(Machine).count()
        if existing > 0:
            return self.db.query(Machine).all()

        machines = []
        for i in range(1, settings.machine_count + 1):
            machines.append(
                Machine(
                    machine_code=f"M-{100 + i}",
                    name=f"Boya Hattı Makinesi {i}",
                    line=self.rng.choice(LINES),
                    machine_type=self.rng.choice(MACHINE_TYPES),
                    ideal_cycle_time=round(float(self.rng.uniform(0.3, 0.8)), 2),
                    status="active",
                )
            )
        self.db.add_all(machines)
        return machines

    def _create_operators(self) -> list[Operator]:
        existing = self.db.query(Operator).count()
        if existing > 0:
            return self.db.query(Operator).all()

        operators = []
        for i in range(1, settings.operator_count + 1):
            operators.append(
                Operator(
                    operator_code=f"OP-{100 + i:03d}",
                    full_name=f"{self.rng.choice(FIRST_NAMES)} {self.rng.choice(LAST_NAMES)}",
                    shift_preference=self.rng.choice(SHIFTS),
                    experience_years=int(self.rng.integers(1, 20)),
                )
            )
        self.db.add_all(operators)
        return operators

    def _generate_production(
        self,
        machines: list[Machine],
        operators: list[Operator],
        count: int,
    ) -> list[ProductionRecord]:
        start_date = datetime(2024, 1, 1, 6, 0, 0)
        records = []

        machine_profiles = {}
        for m in machines:
            machine_profiles[m.id] = {
                "temp_base": float(self.rng.uniform(55, 70)),
                "vib_base": float(self.rng.uniform(2, 5)),
                "energy_base": float(self.rng.uniform(25, 40)),
                "quality_factor": float(self.rng.uniform(0.92, 0.99)),
            }

        for _ in range(count):
            machine = self.rng.choice(machines)
            profile = machine_profiles[machine.id]
            days_offset = int(self.rng.integers(0, 365))
            hour = int(self.rng.integers(0, 24))
            minute = int(self.rng.integers(0, 60))
            tarih_saat = start_date + timedelta(days=days_offset, hours=hour, minutes=minute)

            if 6 <= hour < 14:
                vardiya = "Gündüz"
            elif 14 <= hour < 22:
                vardiya = "Akşam"
            else:
                vardiya = "Gece"

            shift_operators = [o for o in operators if o.shift_preference == vardiya]
            operator = self.rng.choice(shift_operators if shift_operators else operators)

            uretim = int(self.rng.integers(80, 200))
            defect_rate = (1 - profile["quality_factor"]) * self.rng.uniform(0.5, 1.5)
            if vardiya == "Gece":
                defect_rate *= 1.3
            hatali = int(uretim * defect_rate)
            hatali = max(0, min(hatali, uretim))
            saglam = uretim - hatali

            sicaklik = profile["temp_base"] + float(self.rng.normal(0, 5))
            titresim = profile["vib_base"] + float(self.rng.normal(0, 1.5))
            enerji = profile["energy_base"] + float(self.rng.normal(0, 3))
            calisma = float(self.rng.uniform(400, 480))
            durus = float(self.rng.exponential(8))
            durus = min(durus, 80)

            ariza = int(
                (sicaklik > 80 or titresim > 10 or enerji > 55 or durus > 30)
                and self.rng.random() < 0.7
            )

            records.append(
                ProductionRecord(
                    tarih_saat=tarih_saat,
                    machine_id=machine.id,
                    operator_id=operator.id,
                    vardiya=vardiya,
                    uretim_miktari=uretim,
                    saglam_parca=saglam,
                    hatali_parca=hatali,
                    sicaklik=round(sicaklik, 2),
                    titresim=round(max(0, titresim), 2),
                    enerji_tuketimi=round(max(0, enerji), 2),
                    calisma_suresi=round(calisma, 2),
                    durus_suresi=round(durus, 2),
                    ariza_durumu=ariza,
                )
            )

        return records

    def _generate_downtime(
        self,
        machines: list[Machine],
        production_records: list[ProductionRecord],
    ) -> list[DowntimeRecord]:
        records = []
        sample_size = min(len(production_records) // 5, 25000)

        sampled = random.sample(production_records, sample_size)
        for prod in sampled:
            if prod.durus_suresi < 1:
                continue
            records.append(
                DowntimeRecord(
                    machine_id=prod.machine_id,
                    tarih_saat=prod.tarih_saat,
                    vardiya=prod.vardiya,
                    durus_nedeni=self.rng.choice(DOWNTIME_REASONS),
                    durus_suresi=prod.durus_suresi,
                    aciklama=None,
                )
            )
        return records

    def _generate_maintenance(self, machines: list[Machine]) -> list[MaintenanceRecord]:
        records = []
        start = datetime(2024, 1, 1)
        for machine in machines:
            for i in range(int(self.rng.integers(2, 6))):
                records.append(
                    MaintenanceRecord(
                        machine_id=machine.id,
                        tarih_saat=start + timedelta(days=int(i * 60 + self.rng.integers(0, 30))),
                        bakim_tipi=self.rng.choice(["Planlı", "Arızi", "Önleyici"]),
                        aciklama=f"{machine.machine_code} rutin bakım işlemi",
                        maliyet=round(float(self.rng.uniform(500, 5000)), 2),
                        sure_dakika=round(float(self.rng.uniform(30, 240)), 2),
                        teknisyen=f"{self.rng.choice(FIRST_NAMES)} {self.rng.choice(LAST_NAMES)}",
                    )
                )
        return records

    def _bulk_insert(
        self,
        production: list[ProductionRecord],
        downtime: list[DowntimeRecord],
        maintenance: list[MaintenanceRecord],
    ) -> None:
        batch_size = 5000
        for i in range(0, len(production), batch_size):
            self.db.bulk_save_objects(production[i : i + batch_size])
            self.db.commit()

        for i in range(0, len(downtime), batch_size):
            self.db.bulk_save_objects(downtime[i : i + batch_size])
            self.db.commit()

        self.db.bulk_save_objects(maintenance)
        self.db.commit()
