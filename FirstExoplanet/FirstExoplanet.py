import ssl
import os
ssl._create_default_https_context = ssl._create_unverified_context

import lightkurve as lk
import matplotlib.pyplot as plt
import numpy as np

print(f"Working Directory: {os.getcwd()}")

try:
    # We use a direct TIC ID to speed up the metadata search
    # TIC 261136679 is Pi Mensae
    print("Step 1: Contacting NASA MAST Archive...")
    search_result = lk.search_lightcurve("TIC 261136679", author="SPOC", sector=1)
    
    if len(search_result) == 0:
        print("No data found. Check your internet or target name.")
    else:
        print(f"Step 2: Found {len(search_result)} files. Downloading...")
        lc = search_result.download()
        
        print("Step 3: Processing pixels...")
        flat_lc = lc.remove_nans().flatten(window_length=401).remove_outliers()
        folded_lc = flat_lc.fold(period=6.268)

        print("Step 4: Success! Generating Plot...")
        folded_lc.scatter()
        plt.show()

except Exception as e:
    print(f"Mission Aborted. Error: {e}")