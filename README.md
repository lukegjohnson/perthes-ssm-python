Python code to reproduce the statistical shape model (SSM) of hip bones with Perthes' disease deformity presented in:

> [Johnson LG, Mozingo JD, Atkins PR, et al. 2024. A framework for three-dimensional statistical shape modeling of the proximal femur in Legg–Calvé–Perthes disease. Int J Comput Assist Radiol Surg.](https://doi.org/10.1007/s11548-024-03272-2).

Please cite this paper if the code is useful to you!

Exact outputs may vary slightly depending on the platform (Windows 10/11, macOS, etc.) and version of ShapeWorks used. The paper version of the SSM was produced on Windows 10 using ShapeWorks v6.3.0 (this code has been tested on v6.6.1 and should work on newer versions).

## Repository structure

- `Data` folder: contains STL surface representations of proximal femurs and JSON files defining the maximum distal extent of surface landmarks.
- `two_stage_incremental_perthes.py`: the main project script.
- `findMeanShape.py`: a helper script.
- `two_stage_incremental_perthes_params.json`: stores parameters used by the main project script.
- `Output` folder: contains particle files and ShapeWorks spreadsheet files describing final SSMs.

BASE - corresponds to the first stage in a two-stage incremental optimization. This is an SSM optimized on a subset of 5 proximal femurs.

EXTEND - this is the final model after the second stage of incremental optimization. Particle placement is initialized on all remaining femurs using the mean particle coordinates of the BASE model. 

## Running the script

### 1. Rename the original output folder

To prevent the example output being overwritten, rename the folder `Output/two_stage_incremental_perthes` to a variant of your choice.

### 2. Install ShapeWorks

Follow the ShapeWorks installation instructions (includes setting up a conda environment):

[https://sciinstitute.github.io/ShapeWorks/latest/users/install.html](https://sciinstitute.github.io/ShapeWorks/latest/users/install.html)

### 3. Activate the conda environment

```Shell
# Replace shapeworks_661 with whatever you decided to call your environment
conda activate shapeworks_661
```

4. Build a statistical shape model

```Shell
python two_stage_incremental_perthes.py
```

After each stage, the current (BASE or EXTEND) model will open in ShapeWorks Studio for inspection. Code execution will continue when the Studio window is closed. 
