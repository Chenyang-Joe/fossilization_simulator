# fossilization_simulator_MPMdeform

# pipeline

- model preprocess (watertight, rescale)
- mesh to MPM, save MPM
- select deformation region, save for Fracture
- deform MPM, save MPM
- restore according to MPMs saved
- post-process

# Fossilization Simulator MPMdeform

This project simulates deformation using the Moving Least Squares Material Point Method (MLS-MPM). The `main.py` script is the entry point for running simulations based on JSON configuration files.

## Setup Instructions

### 1. Create and Activate a Virtual Environment
To isolate dependencies, it is recommended to use a virtual environment.

#### On Windows:
```powershell
python -m venv venv
.\venv\Scripts\activate
```

#### On macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Necessary Libraries
Install the required dependencies listed in the `environment.yml` file. You can use `pip` to install the necessary libraries.

```bash
pip install -r requirements.txt
```

Alternatively, if you are using `conda`, you can create an environment directly from the `environment.yml` file:

```bash
conda env create -f environment.yml
conda activate fossilization
```

### 3. Install `mpm-pytorch` in Editable Mode
The `mpm-pytorch` library is located in the `libs/MPM-PyTorch` directory. Install it in editable mode:

```bash
cd libs/MPM-PyTorch
pip install -e .
cd ../..
```

### 4. Run Examples
To run an example simulation, use the `main.py` script with the `--json` argument pointing to a configuration file. For example:

```bash
python main.py --json examples/gorilla/deform.json
```

This will execute the simulation based on the parameters defined in the `deform.json` file.

## Example Output
After running the script, the simulation results will be processed and output files will be generated. Check the console for logs and the output directory for results.

## Notes
- Ensure that you have CUDA installed and configured if you want to leverage GPU acceleration.
- For additional configurations, refer to the JSON files in the `examples` directory.



## Todo:
- output json as a record, including force direction.
- Add feature to deform fragments.