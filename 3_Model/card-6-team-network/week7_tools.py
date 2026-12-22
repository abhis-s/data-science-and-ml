"""Card 6 shared tools. The small network itself is defined in the notebook."""
import numpy as np
import pandas as pd
from features import build_holiday_features


def inputs(rows):
    """Known-in-advance calendar inputs in a fixed order, even for one prediction."""
    dates = rows["Datum"]
    groups = rows["Warengruppe"]
    if dates.isna().any() or not groups.isin(range(1, 7)).all():
        raise ValueError("Check dates and product codes (1 to 6).")
    flags = build_holiday_features(rows[["Datum"]])
    holidays = ["is_public_holiday", "is_school_holiday", "is_christmas_eve", "is_new_years_eve"]
    return np.column_stack([
        np.eye(6)[groups.to_numpy(dtype=int) - 1],
        np.eye(7)[dates.dt.weekday],
        np.eye(12)[dates.dt.month - 1],
        flags[holidays].to_numpy(),
    ]).astype("float32")


def loss(model, x, y):
    """Use the same measurement for training and validation."""
    estimate = model(x, training=False).numpy()
    return float(np.mean((estimate - y) ** 2))


def train_epochs(model, x, y, x_valid, y_valid, seed, epochs, batch_size):
    """Shuffle rows reproducibly and record both losses after each pass."""
    rng = np.random.default_rng(seed)
    history = []
    for epoch in range(1, epochs + 1):
        order = rng.permutation(len(x))
        for start in range(0, len(x), batch_size):
            batch = order[start:start + batch_size]
            model.train_on_batch(x[batch], y[batch])
        history.append([epoch, loss(model, x, y), loss(model, x_valid, y_valid)])
    return pd.DataFrame(history, columns=["epoch", "training", "validation"])


def submission(test, template, predictions):
    """Match the official competition order. The caller decides where to save."""
    if len(test) != 1830 or len(template) != 1830:
        raise ValueError("Expected 1,830 official competition rows.")
    if list(template.columns) != ["id", "Umsatz"] or not template.id.is_unique:
        raise ValueError("Invalid submission template.")
    expected = test.Datum.dt.strftime("%y%m%d") + test.Warengruppe.astype(str)
    if not test.id.is_unique or not test.id.astype(str).equals(expected):
        raise ValueError("Check competition dates, product codes and IDs.")
    by_id = pd.Series(np.asarray(predictions).ravel(), index=test.id)
    result = template[["id"]].copy()
    result["Umsatz"] = result.id.map(by_id)
    if not np.isfinite(result.Umsatz).all() or not result.Umsatz.gt(0).all():
        raise ValueError("Missing or invalid predictions. Check the template IDs.")
    return result
