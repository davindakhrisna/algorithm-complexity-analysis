# Algorithm Complexity Analysis

## Setup

Clone the repository and enter it:

```bash
git clone https://github.com/davindakhrisna/algorithm-complexity-analysis.git
cd algorithm-complexity-analysis
```

### Python + uv only (any OS)

Use this on macOS or Windows, or if you do not want Nix.

1. Install uv:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   On Windows (PowerShell):

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

2. Install Python 3.14.7 and create a virtual environment:

   ```bash
   uv python install 3.14.7
   uv venv --python 3.14.7
   ```

3. Activate the environment:

   ```bash
   source .venv/bin/activate        # Linux/macOS
   .venv\Scripts\activate           # Windows
   ```

4. Install the pinned dependencies:

   ```bash
   uv pip install -r requirements.txt
   ```

## Run

```bash
python import_dataset.py
```
