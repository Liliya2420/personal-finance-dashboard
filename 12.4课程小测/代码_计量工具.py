# -*- coding: utf-8 -*-
"""纯 numpy 计量估计工具箱（优化版）：双向固定效应 / 聚类稳健 / 分位数 / 门槛 / 空间面板 ML"""
import numpy as np
import math


def pval(t):
    return math.erfc(abs(float(t)) / math.sqrt(2.0))


def stars(p):
    return '***' if p < 0.01 else ('**' if p < 0.05 else ('*' if p < 0.1 else ''))


def _gmean(Z, codes, ng):
    k = Z.shape[1]
    cnt = np.bincount(codes, minlength=ng).astype(float)
    sums = np.empty((ng, k), dtype=float)
    for j in range(k):
        sums[:, j] = np.bincount(codes, weights=Z[:, j], minlength=ng)
    return (sums / np.maximum(cnt, 1.0)[:, None])[codes]


def two_way_demean(Z, c1, n1, c2, n2, tol=1e-9, maxit=300):
    """双向(个体+时间)组内去均值，迭代至收敛，适用于非平衡面板"""
    Z = np.asarray(Z, dtype=float).copy()
    if Z.ndim == 1:
        Z = Z[:, None]
    for _ in range(maxit):
        old = Z.copy()
        Z -= _gmean(Z, c1, n1)
        Z -= _gmean(Z, c2, n2)
        if np.max(np.abs(Z - old)) < tol:
            break
    return Z


def _lstsq(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def cluster_se(X, e, codes, ncl):
    """CR1 聚类稳健标准误，bincount 快速实现"""
    n, k = X.shape
    Xe = X * e[:, None]
    S = np.empty((ncl, k), dtype=float)
    for j in range(k):
        S[:, j] = np.bincount(codes, weights=Xe[:, j], minlength=ncl)
    meat = S.T @ S
    XtXi = np.linalg.pinv(X.T @ X)
    c = (ncl / (ncl - 1.0)) * ((n - 1.0) / max(n - k, 1))
    V = c * (XtXi @ meat @ XtXi)
    return np.sqrt(np.maximum(np.diag(V), 0)), V


def twfe(y, X, c1, n1, c2, n2, cl_codes=None, ncl=None, names=None):
    """双向固定效应 OLS，返回系数/聚类稳健标准误/t值/p值/within R2"""
    Z = two_way_demean(np.column_stack([y, X]), c1, n1, c2, n2)
    yd, Xd = Z[:, 0], Z[:, 1:]
    b = _lstsq(Xd, yd)
    e = yd - Xd @ b
    ssr = float(e @ e)
    sst = float(yd @ yd)
    r2 = 1 - ssr / sst if sst > 0 else np.nan
    if cl_codes is None:
        cl_codes, ncl = c1, n1
    se, V = cluster_se(Xd, e, cl_codes, ncl)
    t = b / np.where(se > 0, se, np.nan)
    pv = np.array([pval(x) for x in t])
    return dict(b=b, se=se, t=t, p=pv, n=len(y), k=X.shape[1], r2=r2,
                ssr=ssr, e=e, yd=yd, Xd=Xd, V=V, names=names)


def ols_simple(y, X, cl_codes=None, ncl=None):
    n = len(y)
    Xi = np.column_stack([np.ones(n), X])
    b = _lstsq(Xi, y)
    e = y - Xi @ b
    k = Xi.shape[1]
    if cl_codes is None:
        V = (e @ e / (n - k)) * np.linalg.pinv(Xi.T @ Xi)
        se = np.sqrt(np.maximum(np.diag(V), 0))
    else:
        se, V = cluster_se(Xi, e, cl_codes, ncl)
    t = b / np.where(se > 0, se, np.nan)
    return dict(b=b, se=se, t=t, p=np.array([pval(x) for x in t]),
                n=n, k=k, r2=1 - e @ e / ((y - y.mean()) @ (y - y.mean())), e=e)


# ---------------- 分位数回归 (IRLS) ----------------
def qr_fit(y, X, tau, iters=80, eps=1e-5):
    b = _lstsq(X, y)
    k = X.shape[1]
    for _ in range(iters):
        r = y - X @ b
        a = np.maximum(np.abs(r), eps)
        w = np.where(r > 0, tau, 1 - tau) / a
        A = X.T @ (X * w[:, None])
        rhs = X.T @ (y * w)
        try:
            bn = np.linalg.solve(A + 1e-10 * np.eye(k), rhs)
        except np.linalg.LinAlgError:
            break
        if np.max(np.abs(bn - b)) < 1e-8:
            b = bn
            break
        b = bn
    return b


def qr_bootstrap(y, X, taus, B=100, seed=42):
    rng = np.random.default_rng(seed)
    n = len(y)
    out = {t: [] for t in taus}
    for _ in range(B):
        idx = rng.integers(0, n, n)
        yb, Xb = y[idx], X[idx]
        for t in taus:
            out[t].append(qr_fit(yb, Xb, t))
    return {t: np.std(np.array(out[t]), axis=0, ddof=1) for t in taus}


def qr_vcov(y, X, b, tau, cl_codes=None, ncl=None, h=None, hscale=1.0):
    """分位数回归的渐近协方差矩阵（Powell 1991 型核密度 sandwich）。

    H = (1/(2h)) * sum_{|r_i|<=h} x_i x_i'        估计 tau 分位点处的条件密度
    J = sum_i psi_i^2 x_i x_i'                       (独立) 或
        sum_g (sum_{i in g} psi_i x_i)(...)'         (公司聚类稳健)
    V = H^{-1} J H^{-1}，其中 psi_i = tau - 1(r_i < 0)。

    iid 特例下退化为经典结果 V = tau(1-tau)/f(0)^2 * (X'X)^{-1}。
    相比整群 Bootstrap，只需一次矩阵运算，计算量从 O(B*n*k^2*iters) 降到 O(n*k^2)。
    返回 (se, V, h)：se 为各系数标准误。
    """
    n, k = X.shape
    r = y - X @ b
    if h is None:
        s = float(np.std(r))
        iqr = float(np.quantile(r, .75) - np.quantile(r, .25))
        sigma = min(s, iqr / 1.349) if iqr > 0 else s
        h = 0.9 * sigma * n ** (-0.2)          # Silverman 型带宽，随 n 收缩
        if not np.isfinite(h) or h <= 0:
            h = 1e-3
    h *= hscale
    # 均匀核密度估计；带宽过小则自适应放大，保证 H 可逆
    sel = np.abs(r) <= h
    for _ in range(4):
        if sel.sum() >= max(k * 3, 200):
            break
        h *= 1.6
        sel = np.abs(r) <= h
    Xh = X[sel]
    H = (Xh.T @ Xh) / (2.0 * h)
    psi = tau - (r < 0).astype(float)
    if cl_codes is None:
        J = X.T @ (X * (psi ** 2)[:, None])
        c = n / max(n - k, 1)
    else:
        Xp = X * psi[:, None]
        S = np.empty((ncl, k), dtype=float)
        for j in range(k):
            S[:, j] = np.bincount(cl_codes, weights=Xp[:, j], minlength=ncl)
        J = S.T @ S
        c = (ncl / (ncl - 1.0)) * ((n - 1.0) / max(n - k, 1))
    Hi = np.linalg.pinv(H)
    V = c * (Hi @ J @ Hi)
    return np.sqrt(np.maximum(np.diag(V), 0)), V, h


# ---------------- 门槛模型 (Hansen 1999)，预计算 X'X 加速 ----------------
def threshold_search(yd, xd, C, q, ngrid=120, trim=0.10, grid=None):
    if grid is None:
        lo, hi = np.quantile(q, [trim, 1 - trim])
        grid = np.linspace(lo, hi, ngrid)
    X0 = np.column_stack([xd, C])
    k = X0.shape[1]
    G = X0.T @ X0
    g0 = X0.T @ yd
    yy = float(yd @ yd)
    best = (np.inf, None, None, None)
    ssrs = []
    for gval in grid:
        v = xd * (q > gval)
        a = float(v @ v)
        bvec = X0.T @ v
        c = float(v @ yd)
        M = np.empty((k + 1, k + 1))
        M[:k, :k] = G
        M[:k, k] = bvec
        M[k, :k] = bvec
        M[k, k] = a
        rhs = np.concatenate([g0, [c]])
        try:
            coef = np.linalg.solve(M + 1e-9 * np.eye(k + 1), rhs)
        except np.linalg.LinAlgError:
            coef = np.linalg.lstsq(M, rhs, rcond=None)[0]
        ssr = max(yy - float(coef @ rhs), 0.0)
        ssrs.append(ssr)
        if ssr < best[0]:
            best = (ssr, gval, coef[0], coef[k])
    return dict(ssr1=best[0], gamma=best[1], b_low=best[2], b_diff=best[3],
                grid=grid, ssr_grid=np.array(ssrs))


def threshold_bootstrap(yd, xd, C, q, B=200, seed=7, ngrid=100, trim=0.10):
    lo, hi = np.quantile(q, [trim, 1 - trim])
    grid = np.linspace(lo, hi, ngrid)
    X0 = np.column_stack([xd, C])
    k = X0.shape[1]
    G = X0.T @ X0
    yy0 = float(yd @ yd)
    b0 = np.linalg.solve(G + 1e-9 * np.eye(k), X0.T @ yd)
    e0 = yd - X0 @ b0
    ssr0 = max(yy0 - float(b0 @ (X0.T @ yd)), 0.0)
    n = len(yd)
    fit = threshold_search(yd, xd, C, q, grid=grid)
    F_obs = (ssr0 - fit['ssr1']) / (fit['ssr1'] / n)
    rng = np.random.default_rng(seed)
    cnt = 0
    Fs = []
    for _ in range(B):
        e_star = rng.choice(e0, n, replace=True) * rng.choice([-1.0, 1.0], n)
        y_star = X0 @ b0 + e_star
        rhs0 = X0.T @ y_star
        b0s = np.linalg.solve(G + 1e-9 * np.eye(k), rhs0)
        ssr0s = max(float(y_star @ y_star) - float(b0s @ rhs0), 0.0)
        s1 = threshold_search(y_star, xd, C, q, grid=grid)['ssr1']
        Fb = (ssr0s - s1) / (s1 / n)
        Fs.append(Fb)
        if Fb >= F_obs:
            cnt += 1
    p = (1 + cnt) / (B + 1)
    lr = (fit['ssr_grid'] - fit['ssr1']) / (fit['ssr1'] / n)
    ok = fit['grid'][lr <= 7.35]
    ci = (float(ok.min()), float(ok.max())) if len(ok) else (np.nan, np.nan)
    return dict(F=F_obs, p=p, ci=ci, Fs=np.array(Fs), fit=fit, ssr0=ssr0,
                b0=b0, X0=X0, grid=grid)


# ---------------- 空间面板 SAR/SDM：极大似然 ----------------
def sar_panel_ml(yd, Xd, W, N, T, rho_grid=None):
    if rho_grid is None:
        rho_grid = np.linspace(-0.90, 0.90, 181)
    I = np.eye(N)
    Y = yd.reshape(T, N).T                     # N x T
    X = Xd.copy()
    best = (-np.inf, None, None, None, None)
    for rho in rho_grid:
        A = I - rho * W
        sgn, ld = np.linalg.slogdet(A)
        if sgn <= 0:
            continue
        yr = (A @ Y).T.reshape(-1)
        b = _lstsq(X, yr)
        e = yr - X @ b
        s2 = float(e @ e) / len(yd)
        if s2 <= 0:
            continue
        logL = -0.5 * len(yd) * (math.log(2 * math.pi * s2) + 1) + T * ld
        if logL > best[0]:
            best = (logL, rho, b, s2, e)
    logL, rho, b, s2, e = best

    def negll(r):
        A = I - r * W
        sgn, ld = np.linalg.slogdet(A)
        if sgn <= 0:
            return 1e12
        yr = (A @ Y).T.reshape(-1)
        bb = _lstsq(X, yr)
        ee = yr - X @ bb
        ss = max(float(ee @ ee) / len(yd), 1e-12)
        return 0.5 * len(yd) * (math.log(2 * math.pi * ss) + 1) - T * ld
    h = 1e-4
    f0 = negll(rho)
    fp = negll(min(rho + h, 0.999))
    fm = negll(max(rho - h, -0.999))
    hess = (fp - 2 * f0 + fm) / (h * h)
    se_rho = 1 / math.sqrt(hess) if hess > 0 else np.nan
    A = I - rho * W
    Ainv = np.linalg.inv(A)
    k = X.shape[1]
    eff = []
    for j in range(k):
        S = Ainv * b[j]
        direct = float(np.mean(np.diag(S)))
        total = float(np.mean(S.sum(axis=1)))
        eff.append((direct, total - direct, total))
    return dict(logL=logL, rho=rho, se_rho=se_rho,
                t_rho=rho / se_rho if se_rho and se_rho > 0 else np.nan,
                b=b, s2=s2, e=e, eff=eff, Ainv=Ainv, X=X, yd=yd)


def sem_panel_ml(yd, Xd, W, N, T, lam_grid=None):
    """双向固定效应空间误差面板模型 (SEM) 的极大似然估计"""
    if lam_grid is None:
        lam_grid = np.linspace(-0.90, 0.90, 181)
    I = np.eye(N)
    k = Xd.shape[1]
    Y = yd.reshape(T, N).T                       # N x T
    X3 = Xd.reshape(T, N, k).transpose(1, 0, 2)  # N x T x k
    def obj(lam):
        A = I - lam * W
        sgn, ld = np.linalg.slogdet(A)
        if sgn <= 0:
            return 1e12, None, None, None
        ys = (A @ Y).T.reshape(-1)
        Xs = np.column_stack([(A @ X3[:, :, j]).T.reshape(-1) for j in range(k)])
        b = _lstsq(Xs, ys)
        e = ys - Xs @ b
        s2 = max(float(e @ e) / len(yd), 1e-12)
        neg = 0.5 * len(yd) * (math.log(2 * math.pi * s2) + 1) - T * ld
        return neg, b, s2, e
    best = (np.inf, None, None, None, None)
    for lam in lam_grid:
        neg, b, s2, e = obj(lam)
        if neg < best[0]:
            best = (neg, lam, b, s2, e)
    neg0, lam, b, s2, e = best
    h = 1e-4
    f0 = obj(lam)[0]
    fp = obj(min(lam + h, 0.999))[0]
    fm = obj(max(lam - h, -0.999))[0]
    hess = (fp - 2 * f0 + fm) / (h * h)
    se = 1 / math.sqrt(hess) if hess > 0 else np.nan
    return dict(logL=-neg0, lam=lam, se_lam=se,
                t_lam=lam / se if se and se > 0 else np.nan, b=b, s2=s2, e=e)


def moran_i(e, W, perms=999, seed=11):
    n = len(e)
    S0 = W.sum()
    I = (n / S0) * (e @ W @ e) / (e @ e)
    rng = np.random.default_rng(seed)
    sims = np.empty(perms)
    for i in range(perms):
        ep = rng.permutation(e)
        sims[i] = (n / S0) * (ep @ W @ ep) / (ep @ ep)
    z = (I - sims.mean()) / sims.std()
    p = (1 + np.sum(np.abs(sims - sims.mean()) >= abs(I - sims.mean()))) / (perms + 1)
    return dict(I=I, z=z, p=p, sims=sims)
