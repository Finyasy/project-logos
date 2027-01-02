"""Independent reference models, fitted on the training partition only."""

import numpy as np


def baseline(name, train, seed):
    x = np.array([s.x for s in train], dtype=float)
    y = np.array([s.y for s in train], dtype=float)
    if name in ("mean", "linear", "quadratic"):
        n = {"mean": 1, "linear": 2, "quadratic": 3}[name]
        weights, _, rank, _ = np.linalg.lstsq(np.vander(x, n, increasing=True), y, rcond=None)
        if rank != n:
            raise ValueError("rank-deficient baseline")
        return lambda z: np.polynomial.polynomial.polyval(z, weights), {
            "coefficients": weights.tolist(), "parameter_bytes": weights.nbytes}
    if name == "torch":
        import torch
        from torch import nn

        torch.manual_seed(seed)
        model = nn.Sequential(nn.Linear(1, 32), nn.Tanh(), nn.Linear(32, 32),
                              nn.Tanh(), nn.Linear(32, 1)).double()
        center, scale = float(x.mean()), max(float(x.std()), 1e-12)

        def tensor(z):
            return torch.from_numpy((z - center) / scale).reshape(-1, 1)

        inputs, target = tensor(x), torch.from_numpy(y)
        optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
        for _ in range(500):
            optimizer.zero_grad()
            loss = nn.functional.mse_loss(model(inputs).flatten(), target)
            loss.backward()
            optimizer.step()
        model.eval()

        def predict(z):
            with torch.no_grad():
                return model(tensor(z)).flatten().numpy()

        return predict, {"steps": 500, "torch": str(torch.__version__),
                         "parameter_bytes": sum(p.numel()*p.element_size()
                                                for p in model.parameters())}
    if name == "pysr":
        import pysr

        model = pysr.PySRRegressor(
            niterations=10, populations=4, population_size=24, maxsize=20,
            binary_operators=["+", "-", "*", "/"], unary_operators=["sin", "cos", "exp", "log"],
            deterministic=True, parallelism="serial", random_state=seed, precision=64,
            progress=False, verbosity=0, temp_equation_file=True,
        )
        model.fit(x[:, None], y)
        return lambda z: model.predict(z[:, None]), {
            "iterations": 10, "pysr": str(pysr.__version__), "formula": str(model.sympy())}
    raise ValueError(f"unknown baseline {name}")
