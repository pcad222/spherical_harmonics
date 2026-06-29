import numpy as np
import pandas as pd
from sympy import symbols, sqrt, acos, atan2, cos, sin
from sympy import ssoc_legendre, factorial, diff, lambdify


L_MAX = 3


def build_pi_design_matrix(df):
    """
    Build the evaluated spherical-harmonic gradient design matrix.

    Returns:
        basis_matrix: matrix with shape (3N, M)
        lm_df: DataFrame containing l and m values
    """

    x_coord = df["x"].to_numpy(dtype=float)
    y_coord = df["y"].to_numpy(dtype=float)
    z_coord = df["z"].to_numpy(dtype=float)

    x, y, z = symbols("x y z", real=True)

    r = sqrt(x**2 + y**2 + z**2)
    phi = atan2(y, x)
    theta = acos(z / (r + 1e-12))

    pi_x, pi_y, pi_z = [], [], []
    l_val, m_val = [], []

    for l in range(L_MAX + 1):
        lp1 = l + 1

        for m in range(-lp1, lp1 + 1):
            abs_m = abs(m)

            pref = factorial(lp1 - 1) * (-2)**abs_m / factorial(lp1 + abs_m)

            if m >= 0:
                C = pref * cos(m * phi)
            else:
                C = pref * sin(abs_m * phi)

            Sigma = C * r**lp1 * assoc_legendre(lp1, abs_m, cos(theta))

            bx_expr = diff(Sigma, x)
            by_expr = diff(Sigma, y)
            bz_expr = diff(Sigma, z)

            bx_fun = lambdify((x, y, z), bx_expr, "numpy")
            by_fun = lambdify((x, y, z), by_expr, "numpy")
            bz_fun = lambdify((x, y, z), bz_expr, "numpy")

            pi_x.append(bx_fun(x_coord, y_coord, z_coord))
            pi_y.append(by_fun(x_coord, y_coord, z_coord))
            pi_z.append(bz_fun(x_coord, y_coord, z_coord))

            l_val.append(l)
            m_val.append(m)

    lm_df = pd.DataFrame({"l": l_val, "m": m_val})

    pi_x = np.column_stack(pi_x)
    pi_y = np.column_stack(pi_y)
    pi_z = np.column_stack(pi_z)

    basis_matrix = np.vstack([pi_x, pi_y, pi_z])

    return basis_matrix, lm_df


def compute_coeff(df):
    basis_matrix, lm_df = build_pi_design_matrix(df)

    bx = df["bx"].to_numpy(dtype=float)
    by = df["by"].to_numpy(dtype=float)
    bz = df["bz"].to_numpy(dtype=float)

    field = np.concatenate((bx, by, bz))

    coeffs = np.linalg.lstsq(basis_matrix, field, rcond=None)[0]

    glm_df = lm_df.copy()
    glm_df["coeffs"] = coeffs

    pred_df = df[["x", "y", "z"]].copy()

    pi_x, pi_y, pi_z = np.split(basis_matrix, 3)

    pred_df["bx"] = pi_x @ coeffs
    pred_df["by"] = pi_y @ coeffs
    pred_df["bz"] = pi_z @ coeffs

    return pred_df, glm_df