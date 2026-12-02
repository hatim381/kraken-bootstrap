1. Commit `deploy` dans `deployments` : `a85c73af35a3152af4706ca2ee6e00e75372d220` (`deploy kraken-bootstrap bec025359e139813088ca278b697924923aff7b3`).
2. Run Airflow `success` : `manual__2026-12-01T11:49:28.650229+00:00` (DAG `kraken-bootstrap`).
3. Commit de rollback dans `kraken-bootstrap` : `5a09db7cd6a5dfb1a3d0b2165ecd4b71cbd7633a` (`Revert "kraken.yml: schedule 30 6"`).
