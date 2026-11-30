# Algorithm Complexity Analysis

## Requirements

- CPython **3.14.7** (see [Python version](#python-version))
- [uv](https://docs.astral.sh/uv/)
- About 400 MB of free disk space for the cache and output CSV

## Setup

Clone the repository and enter it:

```bash
git clone https://github.com/davindakhrisna/algorithm-complexity-analysis.git
cd algorithm-complexity-analysis
```

### Option A — Nix + direnv (Linux, recommended)

The repo's `flake.nix` provides Python 3.14.7, uv, ruff, pyright, and black.

1. Install Nix with flakes enabled:

   ```bash
   curl --proto '=https' --tlsv1.2 -sSf -L https://install.determinate.systems/nix | sh -s -- install
   ```

2. Install direnv and add its shell hook:

   ```bash
   sudo apt install direnv   # Debian/Ubuntu; use your distro's package manager otherwise
   ```

   ```bash
   echo 'eval "$(direnv hook bash)"' >> ~/.bashrc   # bash
   echo 'eval "$(direnv hook zsh)"' >> ~/.zshrc     # zsh
   ```

   Restart your shell afterwards.

3. Allow direnv:

   ```bash
   direnv allow
   ```

   This creates and activates `.direnv/venv` with Python 3.14.7.

4. Install the pinned dependencies:

   ```bash
   uv pip install -r requirements.txt
   ```

### Option B — Python + uv only (any OS)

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

The script downloads the Kaggle credit-card fraud dataset and writes `creditcard.csv`
in the repo root (284,807 rows × 31 columns). It needs network access to `kaggle.com`;
later runs reuse the cache in `~/.cache/croissant`.

## Python version

Use **CPython 3.14.7**, the version pinned by `.python-version` and provided by the
Nix shell. Every collaborator should use this exact version.

- **Python 3.11 and older: not compatible.** The pinned `networkx`, `numpy`, and
  `scipy` require Python 3.12+.
- **Python 3.14.1: not compatible.** `networkx` 3.7 explicitly excludes that patch
  release.
- **Python 3.12–3.14:** supported by the pinned packages, but use 3.14.7 so everyone
  runs the same interpreter.
- **Python 3.15 and newer:** untested; the pinned wheels target Python 3.12–3.14.
