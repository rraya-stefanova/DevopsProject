from unittest.mock import patch

import pytest


@pytest.mark.parametrize("fails", [True, False])
def test_job_closes_client_and_reports_failure(fails):
    from src.data_aggregation import aggregations

    with patch.object(aggregations, "ClickhouseClient") as factory:
        db = factory.return_value
        if fails:
            db.aggregate.side_effect = RuntimeError("failed")
            with pytest.raises(RuntimeError):
                aggregations.main()
        else:
            aggregations.main()
        db.aggregate.assert_called_once()
        db.close.assert_called_once()
