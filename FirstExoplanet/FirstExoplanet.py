import ssl
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import lightkurve as lk

# --- PRE-FLIGHT SETUP ---
# Fixes SSL handshake issues and sets the save path to your project folder
ssl._create_default_https_context = ssl._create_unverified_context
os.chdir(os.path.dirname(os.path.abspath(__file__)))

print(f"Project Root: {os.getcwd()}")

def run_exoplanet_mission(target_id="TIC 261136679"):
    try:
        # 1. ACQUIRE DATA
        print(f"\nStep 1: Contacting NASA archives for {target_id}...")
        search_result = lk.search_lightcurve(target_id, author="SPOC", sector=1)
        
        if len(search_result) == 0:
            print("No data found. Check target ID or internet connection.")
            return

        lc = search_result.download()
        print(f"Step 2: Downloaded {len(lc)} data points.")

        # 2. SIGNAL PROCESSING (Cleaning)
        print("Step 3: Cleaning and flattening lightcurve...")
        # remove_nans: self-explanatory
        # flatten: removes the star's natural slow brightness variations (rotation)
        # remove_outliers: cuts out camera glitches or cosmic ray hits
        flat_lc = lc.remove_nans().flatten(window_length=401).remove_outliers()

        # 3. DISCOVERY ALGORITHM (Box Least Squares)
        print("Step 4: Running BLS Search (Discovery Mode)...")
        # We search for repeating 'box' dips between 1 and 15 days
        period_grid = np.linspace(1, 15, 5000)
        bls = flat_lc.to_periodogram(method="bls", period=period_grid)
        
        # Identify the strongest signal found by the computer
        best_period = bls.period_at_max_power
        best_t0 = bls.transit_time_at_max_power
        print(f"-> SUCCESS: Found potential planet signal at {best_period:.4f} days!")

        # 4. FOLDING
        # Stacks all orbits on top of each other to increase Signal-to-Noise Ratio (SNR)
        folded_lc = flat_lc.fold(period=best_period, epoch_time=best_t0)

        # 5. DATA EXPORT (For Unity/Unreal)
        print("Step 5: Exporting processed data to CSV...")
        export_df = pd.DataFrame({
            'phase': folded_lc.time.value, 
            'normalized_flux': folded_lc.flux.value
        })
        csv_name = f"{target_id.replace(' ', '_')}_transit.csv"
        export_df.to_csv(csv_name, index=False)
        print(f"-> File saved: {os.path.abspath(csv_name)}")

        # 6. VISUALIZATION
        print("Step 6: Generating discovery plots...")
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
        
        # Plot 1: The Periodogram (The computer's "search space")
        bls.plot(ax=ax1, title="Discovery Periodogram (Highest peak = Best Candidate)")
        
        # Plot 2: The Final Folded Signal
        folded_lc.scatter(ax=ax2, title=f"Folded Lightcurve - Period: {best_period:.3f} days")
        
        plt.tight_layout()
        print("\n--- Mission Complete. Close the plot window to exit. ---")
        plt.show()

    except Exception as e:
        print(f"\n[CRITICAL ERROR]: {e}")

if __name__ == "__main__":
    # You can replace this TIC ID with others found on ExoFOP
    run_exoplanet_mission("TIC 261136679")