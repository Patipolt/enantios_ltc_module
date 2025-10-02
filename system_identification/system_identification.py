import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os

# load the data
# check if the file exists
if not os.path.isfile('temperature_data_20250911_130828.csv'):
    raise FileNotFoundError("The dataset file 'temperature_data_20250911_130828.csv' was not found in the specified path.")
df =pd.read_csv('temperature_data_20250911_130828.csv')
# t = df["t_s"].to_numpy(dtype=float)
# Th = df["T_h_C"].to_numpy(dtype=float)
# Tl = df["T_l_C"].to_numpy(dtype=float)
# Ta = df["T_a_C"].to_numpy(dtype=float)
# Rh = df["r_h_C"].to_numpy(dtype=float)
# u = df["u_W"].to_numpy(dtype=float)

t = df["elapsed_seconds"].to_numpy(dtype=float)
Th = df["holder_temp"].to_numpy(dtype=float)
Tl = df["liquid_temp"].to_numpy(dtype=float)
Ta = df["ambient_temp"].to_numpy(dtype=float)
Rh = df["target_temp"].to_numpy(dtype=float)
u = df["power"].to_numpy(dtype=float)

# # print the first 500 t values for verification
# print("First 500 time values (s):", t[:500])

# # --- compute dt and finite differences ---
# dt = np.median(np.diff(t))  # assume ~uniform sampling
# print(f"Median dt = {dt:.6g} s")
# dTh = Th[1:] - Th[:-1]
# dTl = Tl[1:] - Tl[:-1]

# # --- build the regression design matrices exactly from the physics equations ---
# # ΔTh = a1*u_k + a2*(Tl_k - Th_k) + a3*(Ta_k - Th_k)
# Xh = np.column_stack([
#     u[:-1],
#     (Tl[:-1] - Th[:-1]),
#     (Ta[:-1] - Th[:-1]),
# ])
# Yh = dTh

# # ΔTl = b1*(Th_k - Tl_k) + b2*(Ta_k - Tl_k)
# Xl = np.column_stack([
#     (Th[:-1] - Tl[:-1]),
#     (Ta[:-1] - Tl[:-1]),
# ])
# Yl = dTl

# # --- plain least squares (you can add a tiny ridge if needed) ---
# a1, a2, a3 = np.linalg.lstsq(Xh, Yh, rcond=None)[0]
# b1, b2     = np.linalg.lstsq(Xl, Yl, rcond=None)[0]

# # Manual


# print("Discrete coefficients on full data model:")
# print(f"a1={a1:.6g}, a2={a2:.6g}, a3={a3:.6g},  b1={b1:.6g}, b2={b2:.6g}")


# # ===================================================================
# # Plot all the data
# # ===================================================================

# plt.figure()
# plt.plot(t, Th, label="Th (hot side)")
# plt.plot(t, Tl, label="Tl (cold side)")
# plt.plot(t, Ta, label="Ta (ambient side)")
# plt.plot(t, u, label="u (input scaled)")  # scale u for visibility
# plt.plot(t, Rh, label="Holder reference")
# plt.xlabel("Time (s)")
# plt.ylabel("Temperature (°C)")
# plt.legend()
# plt.title("Temperature Profiles")
# plt.grid()


# # ===================================================================
# # Optional: split the dataset for training and validation
# # ===================================================================

# # # Number of training samples
# # Ntrain = 2700
# # Ntest  = 901

# # # --- Hot side ---
# # Xh_train, Yh_train = Xh[:Ntrain], Yh[:Ntrain]
# # Xh_test,  Yh_test  = Xh[Ntrain:Ntrain+Ntest], Yh[Ntrain:Ntrain+Ntest]

# # # --- Cold side ---
# # Xl_train, Yl_train = Xl[:Ntrain], Yl[:Ntrain]
# # Xl_test,  Yl_test  = Xl[Ntrain:Ntrain+Ntest], Yl[Ntrain:Ntrain+Ntest]

# # # --- Manual fit on training set ---
# # XtX_h = Xh_train.T @ Xh_train
# # Xty_h = Xh_train.T @ Yh_train
# # beta_h = np.linalg.inv(XtX_h) @ Xty_h

# # XtX_l = Xl_train.T @ Xl_train
# # Xty_l = Xl_train.T @ Yl_train
# # beta_l = np.linalg.inv(XtX_l) @ Xty_l

# # a1, a2, a3 = beta_h
# # b1, b2     = beta_l

# # print(f"Trained coefficients (from {Ntrain} samples):")
# # print(f"a1={a1:.6g}, a2={a2:.6g}, a3={a3:.6g},  b1={b1:.6g}, b2={b2:.6g}")



# # ===================================================================
# # Forward simulation with the identified model
# # ===================================================================

# # ================================
# # Forward simulate Th, Tl with model
# # ================================

# def simulate_temperatures(a1, a2, a3, b1, b2, 
#                           u, Ta, Th0, Tl0, 
#                           start_idx=0, length=None):
#     """
#     Simulate Th, Tl forward using the discrete model:
#       ΔTh = a1*u_k + a2*(Tl_k - Th_k) + a3*(Ta_k - Th_k)
#       ΔTl = b1*(Th_k - Tl_k) + b2*(Ta_k - Tl_k)

#     Args:
#       a1..b2 : learned coefficients
#       u, Ta  : full-length arrays from data (W, °C)
#       Th0,Tl0: initial temperatures at start_idx (°C)
#       start_idx: where to begin in the time series (int)
#       length: number of steps to simulate (int). If None, goes to end.

#     Returns:
#       Th_hat, Tl_hat : arrays of length (length+1) including initial state
#     """
#     # set window
#     if length is None:
#         length = len(u) - start_idx - 1  # so that we have u[k ... k+length-1]
#     k0 = start_idx

#     # allocate (length+1) to include initial state
#     Th_hat = np.empty(length + 1, dtype=float)
#     Tl_hat = np.empty(length + 1, dtype=float)

#     # initial condition
#     Th_hat[0] = Th0
#     Tl_hat[0] = Tl0

#     # simulate forward
#     for i in range(length):
#         # index in the original arrays
#         k = k0 + i
#         Th_k = Th_hat[i]
#         Tl_k = Tl_hat[i]
#         Ta_k = Ta[k]
#         u_k  = u[k]

#         dTh_hat = a1*u_k + a2*(Tl_k - Th_k) + a3*(Ta_k - Th_k)
#         dTl_hat = b1*(Th_k - Tl_k) + b2*(Ta_k - Tl_k)

#         Th_hat[i+1] = Th_k + dTh_hat
#         Tl_hat[i+1] = Tl_k + dTl_hat

#     return Th_hat, Tl_hat

# # ----------------
# # Choose window(s)
# # ----------------
# # Example A: simulate the WHOLE dataset (train on full, predict full)
# start_idx = 0
# length    = len(t) - start_idx - 1   # because we predict N-1 increments to get N states

# # initial state: use the true starting temps from your CSV
# Th0 = Th[start_idx]
# Tl0 = Tl[start_idx]

# # simulate
# Th_hat, Tl_hat = simulate_temperatures(a1, a2, a3, b1, b2, u, Ta, Th0, Tl0, start_idx, length)

# # True temps for comparison over the same window (need length+1 points)
# Th_true = Th[start_idx:start_idx + length + 1]
# Tl_true = Tl[start_idx:start_idx + length + 1]
# t_win   = t[start_idx:start_idx + length + 1]

# # -------------
# # Error metrics
# # -------------
# rmse_Th = np.sqrt(np.mean((Th_hat - Th_true)**2))
# rmse_Tl = np.sqrt(np.mean((Tl_hat - Tl_true)**2))
# print(f"RMSE Th over window: {rmse_Th:.6g} °C")
# print(f"RMSE Tl over window: {rmse_Tl:.6g} °C")

# # -----
# # Plots
# # -----
# plt.figure(figsize=(12,5))
# plt.plot(t_win, Th_true, label="Th actual")
# plt.plot(t_win, Th_hat,  label="Th predicted", linestyle="--")
# plt.plot(t_win, Ta[start_idx:start_idx + length + 1], label="Ta (ambient)", linestyle=":")
# plt.title("Hot side temperature Th: actual vs predicted")
# plt.xlabel("Time [s]")
# plt.ylabel("Temperature [°C]")
# plt.legend()
# plt.grid(True)

# plt.figure(figsize=(12,5))
# plt.plot(t_win, Tl_true, label="Tl actual")
# plt.plot(t_win, Tl_hat,  label="Tl predicted", linestyle="--")
# plt.plot(t_win, Ta[start_idx:start_idx + length + 1], label="Ta (ambient)", linestyle=":")
# plt.title("Cold side temperature Tl: actual vs predicted")
# plt.xlabel("Time [s]")
# plt.ylabel("Temperature [°C]")
# plt.legend()
# plt.grid(True)

# plt.show()



# # =========================
# # R² on increments (full data)
# # =========================

# # # predictions (full data)
# # Yh_pred_full = Xh @ np.array([a1, a2, a3])
# # Yl_pred_full = Xl @ np.array([b1, b2])

# # def r2_centered(y_true, y_pred):
# #     y_true = np.asarray(y_true)
# #     y_pred = np.asarray(y_pred)
# #     ss_res = np.sum((y_true - y_pred)**2)
# #     ss_tot = np.sum((y_true - y_true.mean())**2)
# #     return np.nan if ss_tot == 0 else 1.0 - ss_res / ss_tot

# # def r2_uncentered(y_true, y_pred):
# #     # sometimes used for no-intercept models; compares to baseline y_pred=0
# #     y_true = np.asarray(y_true)
# #     y_pred = np.asarray(y_pred)
# #     ss_res = np.sum((y_true - y_pred)**2)
# #     ss_tot0 = np.sum(y_true**2)
# #     return np.nan if ss_tot0 == 0 else 1.0 - ss_res / ss_tot0

# # def r2_adjusted(r2, n, p):
# #     return np.nan if n <= p + 1 else 1.0 - (1.0 - r2) * (n - 1) / (n - p - 1)

# # n_h, p_h = Xh.shape
# # n_l, p_l = Xl.shape

# # r2h = r2_centered(Yh, Yh_pred_full)
# # r2l = r2_centered(Yl, Yl_pred_full)
# # r2h_adj = r2_adjusted(r2h, n_h, p_h)   # p_h = 3
# # r2l_adj = r2_adjusted(r2l, n_l, p_l)   # p_l = 2
# # r2h_unc = r2_uncentered(Yh, Yh_pred_full)
# # r2l_unc = r2_uncentered(Yl, Yl_pred_full)

# # print(f"ΔTh R² (centered)   = {r2h:.6f}, adjusted = {r2h_adj:.6f}, uncentered = {r2h_unc:.6f}")
# # print(f"ΔTl R² (centered)   = {r2l:.6f}, adjusted = {r2l_adj:.6f}, uncentered = {r2l_unc:.6f}")







# # ===================================================================
# # Optional: manually compute the solution for educational purposes
# # ===================================================================

# # manually compute the least squares solution for educational purposes
# XtX_h = Xh.T @ Xh
# Xty_h = Xh.T @ Yh

# XtX_l = Xl.T @ Xl
# Xty_l = Xl.T @ Yl

# # (0) Optional: check conditioning (lower is better; >1e8 is getting dicey)
# cond_h = np.linalg.cond(XtX_h)
# cond_l = np.linalg.cond(XtX_l)
# print(f"cond(XtX_h)={cond_h:.3g}, cond(XtX_l)={cond_l:.3g}")

# # 1) "Paper" way: explicit inverse  (OK for learning, not for production)
# beta_h_inv = np.linalg.inv(XtX_h) @ Xty_h
# beta_l_inv = np.linalg.inv(XtX_l) @ Xty_l

# print("Manual (inv) coefficients:")
# print(f"a1={beta_h_inv[0]:.6g}, a2={beta_h_inv[1]:.6g}, a3={beta_h_inv[2]:.6g},  b1={beta_l_inv[0]:.6g}, b2={beta_l_inv[1]:.6g}")






dt = np.diff(t)
print(dt)
plt.figure()
# plot histogram of dt
plt.hist(dt, bins=50)
plt.xlabel("dt (s)")   
plt.ylabel("Count")
plt.title("Histogram of time differences dt")















# ====================================================================
# ====================================================================

# Try 1-state exact discrete model:
# T_l[k+1] = alpha*T_l[k] + beta*T_h[k] + gamma*T_a[k]

start_idx = 0  # skip first 3 hours (10800 seconds)

# Build regression matrix
Tl_next = Tl[start_idx+1:]
Tl_curr = Tl[start_idx:-1]
Th_curr = Th[start_idx:-1]
Ta_curr = Ta[start_idx:-1]

X = np.column_stack([Tl_curr, Th_curr, Ta_curr])
Y = Tl_next

# Fit coefficients [alpha, beta, gamma]
alpha, beta, gamma = np.linalg.lstsq(X, Y, rcond=None)[0]


df =pd.read_csv('temperature_data_20250910_165642.csv')
# t = df["t_s"].to_numpy(dtype=float)
# Th = df["T_h_C"].to_numpy(dtype=float)
# Tl = df["T_l_C"].to_numpy(dtype=float)
# Ta = df["T_a_C"].to_numpy(dtype=float)
# Rh = df["r_h_C"].to_numpy(dtype=float)
# u = df["u_W"].to_numpy(dtype=float)

t = df["elapsed_seconds"].to_numpy(dtype=float)
Th = df["holder_temp"].to_numpy(dtype=float)
Tl = df["liquid_temp"].to_numpy(dtype=float)
Ta = df["ambient_temp"].to_numpy(dtype=float)
Rh = df["target_temp"].to_numpy(dtype=float)
u = df["power"].to_numpy(dtype=float)


# Predict trajectory
Tl_pred_1s = np.zeros_like(Tl)
Tl_pred_1s[0] = Tl[0]  # initial condition
for k in range(len(Tl)-1):
    Tl_pred_1s[k+1] = alpha*Tl_pred_1s[k] + beta*Th[k] + gamma*Ta[k]

# RMSE
rmse_Tl_1s = np.sqrt(np.mean((Tl_pred_1s - Tl)**2))                                                                                                                                                                                                                                                                                                                                                                                                                                  
print(np.max(np.abs(Tl_pred_1s - Tl)))

print(alpha, beta, gamma, alpha+beta+gamma, rmse_Tl_1s)

Tl_upper = Tl + 2.0  # offset for visibility
Tl_lower = Tl - 2.0  # offset for visibility

plt.figure(figsize=(10,5))
plt.plot(t, Tl, label="Measured liquid temp", linewidth=2)
plt.plot(t, Tl_pred_1s, label="Predicted liquid temp (1-state model)", linestyle="--")
plt.plot(t, Ta, label="Ambient temp", linestyle=":")
plt.plot(t, Th, label="Holder temp", linestyle=":")
plt.plot(t, Rh, label="Holder reference", linestyle=":")
plt.plot(t, Tl_upper, label="Measured liquid temp +2°C", linestyle="-.")  # offset for visibility
plt.plot(t, Tl_lower, label="Measured liquid temp +2°C", linestyle="-.")  # offset for visibility
plt.plot(t, u, label="Input power (scaled)", linestyle=":")  # scale for visibility
# plot vertical line where we start training the model
plt.axvline(x=t[start_idx], color='gray', linestyle='--', label='Model training start')
plt.xlabel("Time [s]")
plt.ylabel("Temperature [°C]")
plt.title("Liquid Temperature: Measured vs 1-state Model Prediction")
plt.legend()
plt.grid(True)
plt.show()
