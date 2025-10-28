import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os


# ===================================================================
# ===================================================================
# SYSTEM IDENTIFICATION
# ===================================================================
# ===================================================================


if not os.path.isfile('system_identification_5_new_case.csv'):
    raise FileNotFoundError("File not found!")
df =pd.read_csv('system_identification_5_new_case.csv')
df.columns = df.columns.str.strip() # remove any leading/trailing spaces in column names


Th = df["Holder_Temp_PT100"].to_numpy(dtype=float)
Tl = df["Liquid_Temp_PT1000"].to_numpy(dtype=float)
Ta = df["Ambient_Temp_PT100"].to_numpy(dtype=float)
Rh = df["Holder_Setpoint"].to_numpy(dtype=float)
I = df["Current"].to_numpy(dtype=float)
V = df["Voltage"].to_numpy(dtype=float)
x = np.arange(len(df))
t = 0.2 * x  # assuming constant 0.2s sampling interval

# # compute u = V * I (power in Watts) but always take the sign from I
u = V * I
u = np.sign(I) * np.abs(u)  # ensure correct sign




# ===================================================================
# ===================================================================
# 2-state model identification via least squares
# ===================================================================
# ===================================================================


# # --- compute dt and finite differences ---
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

# print("Discrete coefficients on full data model:")
# print(f"a1={a1:.6g}, a2={a2:.6g}, a3={a3:.6g},  b1={b1:.6g}, b2={b2:.6g}")

# plt.figure()
# plt.subplot(2,1,1)
# plt.plot(x, Th, label="Th (hot side)")
# plt.plot(x, Tl, label="Tl (cold side)")
# plt.plot(x, Ta, label="Ta (ambient side)")
# plt.plot(x, u, label="u (input scaled)")  # scale u for visibility
# plt.plot(x, Rh, label="Holder reference")
# plt.xlabel("Time (s)")
# plt.ylabel("Temperature (°C)")
# plt.legend()
# plt.title("Temperature Profiles")
# plt.grid()



# # ===================================================================
# # Optional: split the dataset for training and validation
# # ===================================================================

# # Number of training samples
# Ntrain = 2700
# Ntest  = 901

# # --- Hot side ---
# Xh_train, Yh_train = Xh[:Ntrain], Yh[:Ntrain]
# Xh_test,  Yh_test  = Xh[Ntrain:Ntrain+Ntest], Yh[Ntrain:Ntrain+Ntest]

# # --- Cold side ---
# Xl_train, Yl_train = Xl[:Ntrain], Yl[:Ntrain]
# Xl_test,  Yl_test  = Xl[Ntrain:Ntrain+Ntest], Yl[Ntrain:Ntrain+Ntest]

# # --- Manual fit on training set ---
# XtX_h = Xh_train.T @ Xh_train
# Xty_h = Xh_train.T @ Yh_train
# beta_h = np.linalg.inv(XtX_h) @ Xty_h

# XtX_l = Xl_train.T @ Xl_train
# Xty_l = Xl_train.T @ Yl_train
# beta_l = np.linalg.inv(XtX_l) @ Xty_l

# a1, a2, a3 = beta_h
# b1, b2     = beta_l

# print(f"Trained coefficients (from {Ntrain} samples):")
# print(f"a1={a1:.6g}, a2={a2:.6g}, a3={a3:.6g},  b1={b1:.6g}, b2={b2:.6g}")



# # ===================================================================
# # Forward simulation with the identified model
# # ===================================================================

# # Forward simulate Th, Tl with model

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

# # simulate temperatures of Tl driven from measured Th and Ta but keep 2-state model for Th
# def simulate_Tl_from_Th(a1, a2, a3, b1, b2, 
#                         u, Ta, Th, Tl0, 
#                         start_idx=0, length=None):
#     """
#     Simulate Tl forward using the discrete model:
#       ΔTh = a1*u_k + a2*(Tl_k - Th_k) + a3*(Ta_k - Th_k)
#       ΔTl = b1*(Th_k - Tl_k) + b2*(Ta_k - Tl_k)
#     but using measured Th from data.
#     Args:
#       a1..b2 : learned coefficients
#       u, Ta, Th  : full-length arrays from data (W, °C)
#       Tl0: initial temperature at start_idx (°C)
#       start_idx: where to begin in the time series (int)
#       length: number of steps to simulate (int). If None, goes to end.
#     Returns:
#         Tl_hat : array of length (length+1) including initial state
#         """
#     # set window
#     if length is None:
#         length = len(u) - start_idx - 1  # so that we have u[k ... k+length-1]
#     k0 = start_idx

#     # allocate (length+1) to include initial state
#     Th_hat = np.empty(length + 1, dtype=float)
#     Tl_hat = np.empty(length + 1, dtype=float)

#     # initial condition
#     Th_hat[0] = Th[0]
#     Tl_hat[0] = Tl0

#     # simulate forward
#     for i in range(length):
#         # index in the original arrays
#         k = k0 + i
#         Th_k = Th[k]
#         Tl_k = Tl_hat[i]
#         Ta_k = Ta[k]
#         u_k  = u[k]

#         dTh_hat = a1*u_k + a2*(Tl_k - Th_k) + a3*(Ta_k - Th_k)
#         dTl_hat = b1*(Th_k - Tl_k) + b2*(Ta_k - Tl_k)

#         Th_hat[i+1] = Th_k + dTh_hat
#         Tl_hat[i+1] = Tl_k + dTl_hat

#     return Th_hat, Tl_hat


# # Choose window(s)

# # Example A: simulate the WHOLE dataset (train on full, predict full)
# start_idx = 0
# length    = len(t) - start_idx - 1   # because we predict N-1 increments to get N states

# # initial state: use the true starting temps from your CSV
# Th0 = Th[start_idx]
# Tl0 = Tl[start_idx]

# # simulate
# Th_hat, Tl_hat = simulate_temperatures(a1, a2, a3, b1, b2, u, Ta, Th0, Tl0, start_idx, length)
# _, Tl_hat_driven_by_Th = simulate_Tl_from_Th(a1, a2, a3, b1, b2, u, Ta, Th, Tl0, start_idx, length)

# # True temps for comparison over the same window (need length+1 points)
# Th_true = Th[start_idx:start_idx + length + 1]
# Tl_true = Tl[start_idx:start_idx + length + 1]
# t_win   = t[start_idx:start_idx + length + 1]


# # Error metrics

# rmse_Th = np.sqrt(np.mean((Th_hat - Th_true)**2))
# rmse_Tl = np.sqrt(np.mean((Tl_hat - Tl_true)**2))
# rmse_Tl_by_Th = np.sqrt(np.mean((Tl_hat_driven_by_Th - Tl_true)**2))
# print(f"RMSE Th over window: {rmse_Th:.6g} °C")
# print(f"RMSE Tl over window: {rmse_Tl:.6g} °C")
# print(f"RMSE Tl over window (driven by Th): {rmse_Tl_by_Th:.6g} °C")


# # Plots

# plt.figure(figsize=(12,5))
# plt.plot(t_win, Th_true, label="Th actual")
# plt.plot(t_win, Th_hat,  label="Th predicted", linestyle="--")
# plt.plot(t_win, Ta[start_idx:start_idx + length + 1], label="Ta (ambient)", linestyle=":")
# plt.plot(t_win, u[start_idx:start_idx + length + 1], label="u (input)", linestyle=":")
# plt.title("Hot side temperature Th: actual vs predicted")
# plt.xlabel("Time [s]")
# plt.ylabel("Temperature [°C]")
# plt.legend()
# plt.grid(True)

# plt.figure(figsize=(12,5))
# plt.plot(t_win, Tl_true, label="Tl actual", color='blue')
# plt.plot(t_win, Tl_hat,  label="Tl predicted", linestyle="--", color='green')
# plt.plot(t_win, Tl_hat_driven_by_Th,  label="Tl predicted by Th", linestyle="--", color='red')
# plt.plot(t_win, Ta[start_idx:start_idx + length + 1], label="Ta (ambient)", linestyle=":", color='orange')
# plt.plot(t_win, u[start_idx:start_idx + length + 1], label="u (input scaled)", linestyle=":", color='purple')
# plt.title("Cold side temperature Tl: actual vs predicted")
# plt.xlabel("Time [s]")
# plt.ylabel("Temperature [°C]")
# plt.legend()
# plt.grid(True)

# plt.show()

# exit()


# # ===================================================================
# # R² on increments (full data)
# # ===================================================================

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










# ===================================================================
# ===================================================================
# 1-state model identification via least squares
# ===================================================================
# ===================================================================


# # ===================================================================
# # Try 1-state exact discrete model:
# # T_l[k+1] = alpha*T_l[k] + beta*T_h[k] + gamma*T_a[k] + delta
# # ===================================================================

# start_idx = 0 

# # Build regression matrix
# Tl_next = Tl[start_idx+1:]
# Tl_curr = Tl[start_idx:-1]
# Th_curr = Th[start_idx:-1]
# Ta_curr = Ta[start_idx:-1]

# X = np.column_stack([Tl_curr, Th_curr, Ta_curr, np.ones_like(Tl_curr)])
# Y = Tl_next

# # Fit coefficients [alpha, beta, gamma]
# alpha, beta, gamma, delta = np.linalg.lstsq(X, Y, rcond=None)[0]
# print(f"1-state model coefficients:\nalpha={alpha:.6g}, beta={beta:.6g}, gamma={gamma:.6g}, delta={delta:.6g}")

# # Predict trajectory
# Tl_pred_1s = np.zeros_like(Tl)
# Tl_pred_1s[0] = Tl[0]  # initial condition
# for k in range(len(Tl)-1):
#     Tl_pred_1s[k+1] = alpha*Tl_pred_1s[k] + beta*Th[k] + gamma*Ta[k] + delta

# # RMSE
# rmse_Tl_1s = np.sqrt(np.mean((Tl_pred_1s - Tl)**2))
# print(f"1-state model RMSE on full data: {rmse_Tl_1s:.6g} °C")
# print(f"Max. difference: {np.max(np.abs(Tl_pred_1s - Tl))}")

# Tl_upper = Tl + 2.0  # offset for visibility
# Tl_lower = Tl - 2.0  # offset for visibility

# plt.figure(figsize=(10,5))
# plt.plot(t, Tl, label="Measured liquid temp", linewidth=2)
# plt.plot(t, Tl_pred_1s, label="Predicted liquid temp (1-state model)", linestyle="--")
# plt.plot(t, Ta, label="Ambient temp", linestyle=":")
# plt.plot(t, Th, label="Holder temp", linestyle=":")
# plt.plot(t, Rh, label="Holder reference", linestyle=":")
# plt.plot(t, Tl_upper, label="Measured liquid temp +2°C", linestyle=":", color="grey")  # offset for visibility
# plt.plot(t, Tl_lower, label="Measured liquid temp -2°C", linestyle=":", color="grey")  # offset for visibility
# plt.plot(t, u, label="Input power (scaled)", linestyle=":")  # scale for visibility
# # plot vertical line where we start training the model
# plt.axvline(x=t[start_idx], color='gray', linestyle='--', label='Model training start')
# plt.xlabel("Time [s]")
# plt.ylabel("Temperature [°C]")
# plt.title("Liquid Temperature: Measured vs 1-state Model Prediction")
# plt.legend()
# plt.grid(True)
# plt.show()



# ===================================================================
# Try 1-state deviation form:
# ΔTl = alpha*(Tl_k) + beta*(Th_k) + gamma*(Ta_k)
# ===================================================================

plt.figure()
plt.subplot(2,1,1)
plt.plot(x, Th, label="Th (hot side)")
plt.plot(x, Tl, label="Tl (cold side)")
plt.plot(x, Ta, label="Ta (ambient side)")
plt.plot(x, u, label="u (input power)")  # scale u for visibility
plt.plot(x, Rh, label="holder reference")
plt.xlabel("Time (s)")
plt.ylabel("Temperature (°C)")
plt.legend()
plt.title("Training Temperature Profiles")
plt.grid()


dTl = Tl[1:] - Tl[:-1]
X_dev = np.column_stack([
    (Tl[:-1]),
    (Th[:-1]),
    (Ta[:-1]),
])
Y_dev = dTl
alpha_dev, beta_dev, gamma_dev = np.linalg.lstsq(X_dev, Y_dev, rcond=None)[0]
print(f"1-state deviation model coefficients:\nalpha={alpha_dev:.6g}, beta={beta_dev:.6g}, gamma={gamma_dev:.6g}")

# If system identification sampling time is different than controller sampling time, adjust alpha, beta, gamma here
ID_ts = 0.2  # system identification sampling time
controller_ts = 0.5  # controller sampling time
if ID_ts != controller_ts:
    scale_factor = controller_ts / ID_ts
    alpha_dev_ct = alpha_dev * scale_factor
    beta_dev_ct  = beta_dev * scale_factor
    gamma_dev_ct = gamma_dev * scale_factor
    print(f"Adjusted for controller ts={controller_ts}s: alpha={alpha_dev_ct:.6g}, beta={beta_dev_ct:.6g}, gamma={gamma_dev_ct:.6g}")

#IMC / alpha tuning parameters
Alpha = 180
Theta = 10
if ID_ts == controller_ts:
    thau = -controller_ts/alpha_dev
    a = (beta_dev*thau)/controller_ts
    b = (gamma_dev*thau)/controller_ts
    Kp = thau/(a*(Alpha+Theta))
    Ti = thau+Theta
    Ki = (Kp*controller_ts)/Ti
    print(f"Thau = {thau:.6g}, a = {a:.6g}, b = {b:.6g}")
    print(f"IMC/Kp/Ti tuning parameters:\nKp={Kp:.6g}, Ti={Ti:.6g}, Ki={Ki:.6g}")
else:
    thau = -controller_ts/alpha_dev_ct
    a = (beta_dev_ct*thau)/controller_ts
    b = (gamma_dev_ct*thau)/controller_ts
    Kp = thau/(a*(Alpha+Theta))
    Ti = thau+Theta
    Ki = (Kp*controller_ts)/Ti
    print(f"Thau = {thau:.6g}, a = {a:.6g}, b = {b:.6g}")
    print(f"IMC/Kp/Ti tuning parameters:\nKp={Kp:.6g}, Ti={Ti:.6g}, Ki={Ki:.6g}")

# # read data from other file to test the model
# df =pd.read_csv('system_identification_1_near_holder.csv')
# df.columns = df.columns.str.strip()
# Th = df["Holder_Temp_PT100"].to_numpy(dtype=float)
# Tl = df["Liquid_Temp_PT1000"].to_numpy(dtype=float)
# Ta = df["Ambient_Temp_PT100"].to_numpy(dtype=float)
# Rh = df["Holder_Setpoint"].to_numpy(dtype=float)
# I = df["Current"].to_numpy(dtype=float)
# V = df["Voltage"].to_numpy(dtype=float)
# x = np.arange(len(df))
# t = 0.5 * x  # assuming constant 0.5s sampling interval
# # compute u = V * I (power in Watts) but always take the sign from I
# u = V * I
# u = np.sign(I) * np.abs(u)  # ensure correct sign


Tl_upper = Tl + 2.0  # offset for visibility
Tl_lower = Tl - 2.0  # offset for visibility

# Predict trajectory
Tl_pred_1s_dev = np.zeros_like(Tl)
Tl_pred_1s_dev[0] = Tl[0]  # initial condition
for k in range(len(Tl)-1):
    dTl_k = (alpha_dev*(Tl_pred_1s_dev[k]) +
             beta_dev*(Th[k]) +
             gamma_dev*(Ta[k]))
    Tl_pred_1s_dev[k+1] = Tl_pred_1s_dev[k] + dTl_k
# RMSE
rmse_Tl_1s_dev = np.sqrt(np.mean((Tl_pred_1s_dev - Tl)**2))
print(f"1-state deviation model RMSE on full data: {rmse_Tl_1s_dev:.6g} °C")
print(f"Max. difference: {np.max(np.abs(Tl_pred_1s_dev - Tl))}")


plt.subplot(2,1,2)
plt.plot(t, Tl, label="Measured liquid temp", linewidth=2)
plt.plot(t, Tl_pred_1s_dev, label="Predicted liquid temp (1-state deviation model)", linestyle="--", color='orange')
plt.plot(t, Ta, label="Ambient temp", linestyle=":")
plt.plot(t, Tl_upper, label="Measured liquid temp +2°C", linestyle=":", color="grey")  # offset for visibility
plt.plot(t, Tl_lower, label="Measured liquid temp -2°C", linestyle=":", color="grey")  # offset for visibility
# plt.plot(t, u, label="Input power (scaled)", linestyle=":")  # scale for visibility
plt.xlabel("Time [s]")
plt.ylabel("Temperature [°C]")
plt.title("Testing Liquid Temperature: Measured vs 1-state Deviation Model Prediction")
# Put this coefficients in the text box on the plot
coefficients = f"alpha: {alpha_dev:.5f}, beta: {beta_dev:.5f}, gamma: {gamma_dev:.5f}"
plt.text(0.1, 0.9, coefficients, transform=plt.gca().transAxes, fontsize=10,
         verticalalignment='bottom', horizontalalignment='center', bbox=dict(facecolor='white', alpha=0.5))
plt.legend()
plt.grid(True)
plt.show()


# # ===================================================================
# # Try 1-state deviation form with steady state subtraction:
# # ΔTl = alpha*(Tl_k - Tl_ss) + beta*(Th_k - Th_ss) + gamma*(Ta_k - Ta_ss)
# # ===================================================================

# start_idx = 0 

# # Build regression matrix
# Tl_upper = Tl + 2.0  # offset for visibility
# Tl_lower = Tl - 2.0  # offset for visibility
# Tl_ss = np.mean(Tl)   # not good using mean of full data because it is not one operating point steady state
# Th_ss = np.mean(Th)   # not good using mean of full data because it is not one operating point steady state
# Ta_ss = np.mean(Ta)   # not good using mean of full data because it is not one operating point steady state


# dTl = Tl[1:] - Tl[:-1]
# X_dev = np.column_stack([
#     (Tl[:-1] - Tl_ss),
#     (Th[:-1] - Th_ss),
#     (Ta[:-1] - Ta_ss),
# ])
# Y_dev = dTl
# alpha_dev, beta_dev, gamma_dev = np.linalg.lstsq(X_dev, Y_dev, rcond=None)[0]
# print(f"1-state deviation model coefficients:\nalpha={alpha_dev:.6g}, beta={beta_dev:.6g}, gamma={gamma_dev:.6g}")
# # Predict trajectory
# Tl_pred_1s_dev = np.zeros_like(Tl)
# Tl_pred_1s_dev[0] = Tl[0]  # initial condition
# for k in range(len(Tl)-1):
#     dTl_k = (alpha_dev*(Tl_pred_1s_dev[k] - Tl_ss) +
#              beta_dev*(Th[k] - Th_ss) +
#              gamma_dev*(Ta[k] - Ta_ss))
#     Tl_pred_1s_dev[k+1] = Tl_pred_1s_dev[k] + dTl_k
# # RMSE
# rmse_Tl_1s_dev = np.sqrt(np.mean((Tl_pred_1s_dev - Tl)**2))
# print(f"1-state deviation model RMSE on full data: {rmse_Tl_1s_dev:.6g} °C")
# print(f"Max. difference: {np.max(np.abs(Tl_pred_1s_dev - Tl))}")
# plt.figure(figsize=(10,5))
# plt.plot(t, Tl, label="Measured liquid temp", linewidth=2)
# plt.plot(t, Tl_pred_1s_dev, label="Predicted liquid temp (1-state deviation model)", linestyle="--")
# plt.plot(t, Ta, label="Ambient temp", linestyle=":")
# plt.plot(t, Th, label="Holder temp", linestyle=":")
# plt.plot(t, Rh, label="Holder reference", linestyle=":")
# plt.plot(t, Tl_upper, label="Measured liquid temp +2°C", linestyle=":", color="grey")  # offset for visibility
# plt.plot(t, Tl_lower, label="Measured liquid temp -2°C", linestyle=":", color="grey")  # offset for visibility
# plt.plot(t, u, label="Input power (scaled)", linestyle=":")  # scale for visibility
# plt.xlabel("Time [s]")
# plt.ylabel("Temperature [°C]")
# plt.title("Liquid Temperature: Measured vs 1-state Deviation Model Prediction with ss Subtraction")
# plt.legend()
# plt.show()


# # ===================================================================
# # Try 1-state deviation form:
# # ΔTl = b1*(Th - Tl) + b2*(Ta - Tl)
# # ===================================================================

# dTl = Tl[1:] - Tl[:-1]
# phi1 = Th[:-1] - Tl[:-1]
# phi2 = Ta[:-1] - Tl[:-1]
# X = np.column_stack([phi1, phi2])
# b1, b2 = np.linalg.lstsq(X, dTl, rcond=None)[0]

# # Rollout
# Tl_hat = Tl.copy()
# for k in range(len(Tl)-1):
#     dTl_hat = b1*(Th[k]-Tl_hat[k]) + b2*(Ta[k]-Tl_hat[k])
#     Tl_hat[k+1] = Tl_hat[k] + dTl_hat

# rmse_Tl = np.sqrt(np.mean((Tl_hat - Tl)**2))
# print(f"1-state deviation model RMSE on full data: {rmse_Tl:.6g} °C")
# print(f"Max. difference: {np.max(np.abs(Tl_hat - Tl))}")
# plt.figure(figsize=(10,5))
# plt.plot(t, Tl, label="Measured liquid temp", linewidth=2)
# plt.plot(t, Tl_hat, label="Predicted liquid temp (1-state deviation model)", linestyle="--")
# plt.plot(t, Ta, label="Ambient temp", linestyle=":")
# plt.plot(t, Th, label="Holder temp", linestyle=":")
# plt.plot(t, Rh, label="Holder reference", linestyle=":")
# plt.plot(t, u, label="Input power (scaled)", linestyle=":")  # scale for visibility
# plt.xlabel("Time [s]")
# plt.ylabel("Temperature [°C]")
# plt.title("Liquid Temperature: Measured vs 1-state Deviation Model Prediction (2 fits)")
# plt.legend()
# plt.grid(True)
# plt.show()




# ===================================================================
# ===================================================================
# CONTROL RESULTS
# ===================================================================
# ===================================================================


# control_result_1.csv system_identification_1_near_holder.csv for training ?? Not sure
# control_result_2.csv using system_identification_2_far_holder_lab.csv for training ?? Not sure
# control_result_3.csv using system_identification_3_far_holder.csv for training
# control_result_4.csv using system_identification_3_far_holder.csv for training
# control_result_5.csv using system_identification_4_near_holder_office.csv for training
# control_result_5.csv using system_identification_4_near_holder_office.csv for training on ESP32C3


# read the control result from the file
df =pd.read_csv('control_result_6.csv')
df.columns = df.columns.str.strip()
Tl = df["Liquid_Temp_Sensor"].to_numpy(dtype=float)
Predicted_Tl = df["Predicted_Liquid_Temp"].to_numpy(dtype=float)
r_Tl = df["Liquid_Temp_Setpoint"].to_numpy(dtype=float)
r_H = df["Ref_Holder_Temp"].to_numpy(dtype=float)
Integral = df["Integral"].to_numpy(dtype=float)
Th = df["Actual_Holder_Temp"].to_numpy(dtype=float)
Ta = df["Ambient_Temp"].to_numpy(dtype=float)
trigger = df["Control_Output_to_TEC"].to_numpy(dtype=float)
x = np.arange(len(df))
t = 0.5 * x  # assuming constant 0.5s sampling interval

Tl_upper = r_Tl + 2.0  # offset for visibility
Tl_lower = r_Tl - 2.0  # offset for visibility

# compute RMSE
rmse_Tl_control = np.sqrt(np.mean((Predicted_Tl - Tl)**2))
print(f"Control RMSE on liquid temp: {rmse_Tl_control:.6g} °C")
print(f"Max. difference: {np.max(np.abs(Predicted_Tl - Tl))}")

plt.figure()
plt.plot(t, Tl, label="Measured liquid temp", linestyle="--", linewidth=2)
plt.plot(t, Predicted_Tl, label="Predicted liquid temp")
plt.fill_between(t, Tl_lower, Tl_upper, color='lightblue', alpha=0.5, label="Control liquid temp range")
plt.plot(t, r_Tl, label="Liquid temp setpoint", color='green', linewidth=2)
plt.plot(t, r_H, label="Holder temp reference", linestyle=":")
plt.plot(t, Th, label="Actual holder temp", linestyle=":")
plt.plot(t, Ta, label="Ambient temp", linestyle=":")
# draw vertical line where trigger = 1
for i in range(1, len(trigger)):
    if trigger[i] == 1 and trigger[i-1] == 0:
        plt.axvline(x=t[i], color='grey', linestyle='--', linewidth=0.5)
plt.xlabel("Time [s]")
plt.ylabel("Temperature [°C]")
plt.title("Control Results: Liquid Temperature Control")
plt.legend()
plt.grid(True)
plt.show()