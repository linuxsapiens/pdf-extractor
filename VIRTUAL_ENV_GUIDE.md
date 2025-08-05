# Virtual Environment Guide

## What is a virtual environment?

A virtual environment is an isolated directory that contains a specific installation of Python and its packages. This allows:

- ✅ **Isolation**: Project dependencies don't interfere with the system
- ✅ **Reproducibility**: Same environment on different machines
- ✅ **Cleanliness**: Easy removal without affecting the system
- ✅ **Version control**: Different package versions per project

## Virtual environment structure

```
text-extract/
├── venv/                    # Virtual environment directory
│   ├── bin/                 # Executable scripts
│   │   ├── python          # Environment Python
│   │   ├── pip             # Package manager
│   │   ├── activate        # Activation script
│   │   └── deactivate      # Deactivation script
│   ├── lib/                # Installed libraries
│   └── include/            # Header files
├── main.py                 # Your application
└── requirements.txt        # Dependencies
```

## Basic commands

### Create virtual environment
```bash
python3 -m venv venv
```

### Activate virtual environment
```bash
source venv/bin/activate
```

### Deactivate virtual environment
```bash
deactivate
```

### Verify active environment
```bash
echo $VIRTUAL_ENV
which python
which pip
```

## Convenience scripts

The `install.sh` script automatically creates these scripts:

### `activate_env.sh`
Activates the virtual environment and shows useful information:
```bash
./activate_env.sh
```

### `run_api.sh`
Runs the API with the virtual environment activated:
```bash
./run_api.sh
```

### `test_api.sh`
Runs the test client with the virtual environment activated:
```bash
./test_api.sh
```

## Package management

### Install dependencies
```bash
# With virtual environment activated
pip install -r requirements.txt
```

### Install additional package
```bash
pip install package_name
```

### View installed packages
```bash
pip list
```

### Update pip
```bash
pip install --upgrade pip
```

### Generate requirements.txt
```bash
pip freeze > requirements.txt
```

### Uninstall package
```bash
pip uninstall package_name
```

### Check package info
```bash
pip show package_name
```

## Environment variables

### Set environment variables
```bash
# Temporary (current session)
export VARIABLE_NAME=value

# Permanent (add to ~/.bashrc)
echo 'export VARIABLE_NAME=value' >> ~/.bashrc
source ~/.bashrc
```

### Common environment variables
```bash
# Python path
export PYTHONPATH="${PYTHONPATH}:/path/to/your/project"

# API configuration
export API_HOST=0.0.0.0
export API_PORT=8000
export DEBUG=True
```

## Troubleshooting

### Virtual environment not found
```bash
# Check if venv module is installed
python3 -m venv --help

# Install if missing (Ubuntu/Debian)
sudo apt-get install python3-venv

# Install if missing (CentOS/RHEL)
sudo yum install python3-venv
```

### Permission denied
```bash
# Fix permissions
chmod +x venv/bin/activate
chmod +x venv/bin/python
chmod +x venv/bin/pip
```

### Package installation errors
```bash
# Update pip first
pip install --upgrade pip

# Install with verbose output
pip install -v package_name

# Install with specific version
pip install package_name==1.2.3
```

### Environment conflicts
```bash
# Check which Python is being used
which python
python --version

# Check pip location
which pip
pip --version

# Verify virtual environment is active
echo $VIRTUAL_ENV
```

## Best practices

### Always activate before working
```bash
# Always activate the virtual environment
source venv/bin/activate

# Your prompt should show (venv)
(venv) user@machine:~/text-extract$
```

### Keep requirements.txt updated
```bash
# After installing new packages
pip freeze > requirements.txt

# Review what's being installed
pip list --format=freeze
```

### Use specific versions
```bash
# Install specific version
pip install package_name==1.2.3

# Install compatible version
pip install "package_name>=1.0,<2.0"
```

### Clean up unused packages
```bash
# List packages
pip list

# Uninstall unused packages
pip uninstall package_name

# Reinstall from requirements.txt
pip install -r requirements.txt
```

## Advanced usage

### Create environment with specific Python version
```bash
# Use specific Python version
python3.9 -m venv venv

# Or specify full path
/usr/bin/python3.9 -m venv venv
```

### Clone environment
```bash
# Create new environment with same packages
python3 -m venv new_venv
source new_venv/bin/activate
pip install -r requirements.txt
```

### Export/Import environment
```bash
# Export current environment
pip freeze > requirements.txt

# Import in new environment
pip install -r requirements.txt
```

### Use virtualenv instead of venv
```bash
# Install virtualenv
pip install virtualenv

# Create environment
virtualenv venv

# Activate
source venv/bin/activate
```

## Integration with IDEs

### VS Code
1. Open the project folder
2. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
3. Type "Python: Select Interpreter"
4. Choose the interpreter from `./venv/bin/python`

### PyCharm
1. Go to File → Settings → Project → Python Interpreter
2. Click the gear icon → Add
3. Choose "Existing Environment"
4. Select `./venv/bin/python`

### Jupyter Notebook
```bash
# Install ipykernel in your virtual environment
pip install ipykernel

# Register the kernel
python -m ipykernel install --user --name=text-extract --display-name="Python (text-extract)"
```

## Security considerations

### Don't commit virtual environment
```bash
# Add to .gitignore
echo "venv/" >> .gitignore
echo "__pycache__/" >> .gitignore
echo "*.pyc" >> .gitignore
```

### Use requirements.txt for dependencies
```bash
# Don't install packages globally
pip install --user package_name  # Avoid this

# Use virtual environment instead
source venv/bin/activate
pip install package_name
```

### Regular updates
```bash
# Update packages regularly
pip install --upgrade pip
pip install --upgrade -r requirements.txt

# Check for security vulnerabilities
pip list --outdated
```

## Performance tips

### Use pip cache
```bash
# Enable pip cache
pip config set global.cache-dir ~/.cache/pip

# Clear cache if needed
pip cache purge
```

### Optimize installation
```bash
# Install with no cache (if space is limited)
pip install --no-cache-dir package_name

# Install with specific index
pip install -i https://pypi.org/simple/ package_name
```

### Monitor disk usage
```bash
# Check virtual environment size
du -sh venv/

# Check largest packages
pip list --format=freeze | sort -k2 -V
```

## Migration and backup

### Backup your environment
```bash
# Export current state
pip freeze > requirements_backup.txt

# Save environment info
python --version > python_version.txt
pip --version > pip_version.txt
```

### Restore environment
```bash
# Create new environment
python3 -m venv new_venv
source new_venv/bin/activate

# Install from backup
pip install -r requirements_backup.txt
```

### Migrate between systems
```bash
# On source system
pip freeze > requirements.txt

# Transfer requirements.txt to target system
# Create new environment and install
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
``` 