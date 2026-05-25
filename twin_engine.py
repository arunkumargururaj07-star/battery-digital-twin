import pandas as pd
import pybamm
import matplotlib.pyplot as plt
import numpy as np


def run_demo():
    print("--- EV Digital Twin Phase 2 Prototype ---")
    try:
        user_current = float(input("Enter Discharge Current (Try 1.5 for a good match): "))
    except:
        user_current = 1.5

    # 1. Load Physical Data
    physical_df = pd.read_csv("physical_battery_data.csv")
    physical_df = physical_df[physical_df['Voltage [V]'] > 2.8]
    time_pts = physical_df['Time [s]'].values

    # 2. Virtual Twin Simulation (Using high-capacity parameters)
    # We use the 'Chen2020' parameter set which represents a Tesla Model 3 cell
    model = pybamm.lithium_ion.SPM()
    params = pybamm.ParameterValues("Chen2020")

    params.update({
        "Current function [A]": user_current,
        "Lower voltage cut-off [V]": 2.8
    })

    print("Syncing Virtual Twin with Physics Engine...")
    sim = pybamm.Simulation(model, parameter_values=params)
    sol = sim.solve(t_eval=time_pts)

    # 3. Extract Data
    v_virtual = sol["Terminal voltage [V]"](time_pts)
    # SOC calculation
    cap = sol["Discharge capacity [A.h]"](time_pts)
    soc = 100 * (1 - (cap / (max(cap) + 0.1)))  # Normalized SOC

    # 4. Plotting
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))

    # Voltage Plot
    ax1.plot(time_pts, physical_df['Voltage [V]'], 'r', label="Physical Twin (Actual Sensors)", linewidth=2)
    ax1.plot(time_pts, v_virtual, 'b--', label="Virtual Twin (Physics-Based)", linewidth=2)
    ax1.set_title(f"EV Battery Digital Twin: Physical vs. Virtual (Current: {user_current}A)", fontsize=14)
    ax1.set_ylabel("Voltage [V]", fontsize=12)
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # SOC Plot
    ax2.plot(time_pts, soc, 'g', label="Physics-Predicted SOC (%)", linewidth=2)
    ax2.set_ylabel("State of Charge [%]", fontsize=12)
    ax2.set_xlabel("Time [Seconds]", fontsize=12)
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # 5. Health Analytics Logic
    avg_gap = np.mean(np.abs(v_virtual - physical_df['Voltage [V]']))
    soh = 100 - (avg_gap * 12)

    # Status color
    status = "HEALTHY" if soh > 90 else "DEGRADATION DETECTED"
    color = "green" if soh > 90 else "red"

    plt.figtext(0.5, 0.02, f"Diagnostic: {status} | Estimated SOH: {soh:.1f}% | Avg Error: {avg_gap:.3f}V",
                ha="center", fontsize=12, bbox={"facecolor": color, "alpha": 0.2, "pad": 5})

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    print(f"Success! Estimated Battery SOH: {soh:.1f}%")
    plt.show()


if __name__ == "__main__":
    run_demo()