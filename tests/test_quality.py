"""Contrôles qualité du job kraken-bootstrap (Lab 4, version étudiant).

Fichier à copier dans ton dépôt kraken-bootstrap sous `tests/test_quality.py`.
- Les contrôles `unit` travaillent sur un DataFrame en mémoire.
- Les contrôles `integration` lisent la sortie Parquet du job.
- Tout le fichier est marqué `quality` : `pytest -m quality` lance la porte qualité.

Ton travail : implémenter les DEUX contrôles marqués « À implémenter » ci-dessous
(voir l'énoncé du Lab 4). Un contrôle est fourni ; les trois autres restent `skip` pour l'instant.
"""

import os
from pathlib import Path

import pandas as pd
import pytest

from app.main import REQUIRED_COLUMNS, run, transform

pytestmark = pytest.mark.quality

ROOT = Path(__file__).resolve().parents[1]
# Même variable que le job : SOURCE_URL=<fichier cassé> doit faire échouer la porte.
SOURCE = os.environ.get("SOURCE_URL", str(ROOT / "data" / "stations.csv"))
EXPECTED_STATUS = {"ok", "empty", "full"}


def small_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "station_id": [1, 2, 3],
            "name": ["Victoire", "Quinconces", "Gare"],
            "bikes_available": [5, 0, 10],
            "docks_available": [5, 10, 0],
            "lat": [44.83, 44.84, 44.82],
            "lon": [-0.57, -0.57, -0.55],
            "updated_at": ["2026-11-09T08:00:00"] * 3,
        }
    )


@pytest.fixture(scope="module")
def job_output(tmp_path_factory) -> pd.DataFrame:
    out_dir = tmp_path_factory.mktemp("out")
    return pd.read_parquet(run(SOURCE, str(out_dir)))


# --- unit -----------------------------------------------------------------


@pytest.mark.unit
def test_unit_status_is_a_known_value():
    # Sur un petit jeu en mémoire : chaque status produit par transform est connu.
    status = transform(small_frame())["status"]
    inconnus = sorted(set(status) - EXPECTED_STATUS)
    assert not inconnus, f"status inconnus : {inconnus}"


# --- integration ----------------------------------------------------------


@pytest.mark.integration
def test_integration_row_count_is_plausible(job_output):
    # Fourni : sur une table vide, les deux contrôles à écrire passeraient quand même.
    assert len(job_output) >= 5


@pytest.mark.integration
def test_integration_fill_rate_is_between_0_and_1(job_output):
    # Un taux de remplissage est une proportion : 0 (vide) à 1 (pleine).
    hors_bornes = job_output.loc[~job_output["fill_rate"].between(0, 1), "station_id"].tolist()
    assert not hors_bornes, f"fill_rate hors de [0, 1] pour station_id : {hors_bornes}"


@pytest.mark.integration
def test_integration_key_columns_have_no_nulls(job_output):
    # À implémenter : contrôle 1 sur 2.
    # Indice : pour chaque colonne clé (station_id, name, fill_rate, status),
    # vérifie qu'aucune valeur n'est manquante (notna).
    for col in ["station_id", "name", "fill_rate", "status"]:
        assert job_output[col].notna().all(), f"valeurs manquantes dans {col}"


@pytest.mark.integration
def test_integration_station_id_is_unique(job_output):
    # À implémenter : contrôle 2 sur 2.
    # Indice : station_id doit être unique dans la sortie.
    doublons = job_output.loc[job_output["station_id"].duplicated(), "station_id"].tolist()
    assert job_output["station_id"].is_unique, f"station_id en double : {doublons}"


@pytest.mark.integration
def test_integration_columns_and_types(job_output):
    # Le contrat de sortie : les colonnes d'entrée + fill_rate + status, avec les bons types.
    attendues = REQUIRED_COLUMNS + ["fill_rate", "status"]
    assert list(job_output.columns) == attendues, f"colonnes : {list(job_output.columns)}"
    assert pd.api.types.is_integer_dtype(job_output["station_id"]), "station_id doit être entier"
    assert pd.api.types.is_float_dtype(job_output["fill_rate"]), "fill_rate doit être décimal"
    assert job_output["status"].map(type).eq(str).all(), "status doit être du texte"
