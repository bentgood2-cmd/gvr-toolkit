"""SIGReg (Balestriero & LeCun 2025, arXiv:2511.08544), written from the paper's definition, not from its code (CC BY-NC 4.0):
for random unit directions a, the Epps–Pulley statistic of the projected batch z = X a against N(0, 1),
    EP(z) = N * integral over t of |mean_j exp(i t z_j) - exp(-t^2/2)|^2 * exp(-t^2/2) dt,
estimated by the trapezoidal rule on t in [-T, T] (the integrand is even, so 2 x [0, T]); averaged over directions."""
import torch, math


def epps_pulley(X, n_dirs=256, T=3.0, n_t=17, gen=None):
    """X: (N, d). Returns the mean statistic over n_dirs random unit directions (differentiable in X)."""
    N, d = X.shape
    A = torch.randn(d, n_dirs, generator=gen, dtype=X.dtype); A = A / A.norm(dim=0, keepdim=True)
    Z = X @ A                                                      # (N, n_dirs)
    t = torch.linspace(0.0, T, n_t, dtype=X.dtype)
    w = torch.full((n_t,), T / (n_t - 1), dtype=X.dtype); w[0] = w[-1] = T / (2 * (n_t - 1))
    w = 2 * w * torch.exp(-t ** 2 / 2)                             # trapezoid on [0,T], doubled; Gaussian window
    tz = Z[..., None] * t                                          # (N, n_dirs, n_t)
    re = torch.cos(tz).mean(0) - torch.exp(-t ** 2 / 2); im = torch.sin(tz).mean(0)
    return (N * ((re ** 2 + im ** 2) @ w)).mean()
