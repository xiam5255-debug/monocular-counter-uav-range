# Numerical reproduction

Use Python 3.12, NumPy 2.5.4 and PyTorch 2.11.0. The reference runs used PyTorch 2.11.0+cu128 on CPU, 14 threads, and the seed 0. Run the commands in the [top-level README](../README.md). The checks use only NumPy. To regenerate neural predictions use train.py. No pretrained files are loaded.

The sequential fold order is S11, S12, S13, S1 through S10. The fit uses 200 epochs of Adam at 0.002, Smooth L1 loss, batches of 256 and 4% multiplicative Gaussian training noise. The MLP has two 32-unit ReLU hidden layers. The GRU has a hidden size of 16. Both output ratios at 12, 30 and 60 frames. For Fig. 2(c) a single augmentation stream spans all folds. For Table 3 reset the augmentation RNG per fold and train MLP then GRU. At each test noise level take the median across seeds 500–502 within each fold, then across folds. Test noise affects the input and its normalizing width. Saved results include all three seeds per level, including the unperturbed baseline.

The model files store fold-level scores. The evaluate.py script recomputes the two deterministic LOO baselines and the non-neural checks. Use the train.py commands for an independent model comparison. Variations in floating-point reduction and thread scheduling can affect the last digits and training trajectories.
