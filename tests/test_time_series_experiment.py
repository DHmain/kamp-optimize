import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from services.time_series_experiment import make_expanding_window_folds


def test_expanding_folds_preserve_order_and_partition_validation() -> None:
    folds = make_expanding_window_folds(24, min_train_windows=12, folds=3)
    assert [len(valid) for _, valid in folds] == [4, 4, 4]
    assert all(train.stop == valid.start for train, valid in folds)
    assert folds[-1][1].stop == 24
