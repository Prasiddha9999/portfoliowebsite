# How to Activate Virtual Environment

## For Windows (Git Bash / MINGW64):

```bash
# Activate virtual environment
source venv/Scripts/activate

# Or if that doesn't work:
. venv/Scripts/activate

# Or using the full path:
source ./venv/Scripts/activate
```

## For Windows (Command Prompt / PowerShell):

```cmd
# Command Prompt
venv\Scripts\activate

# PowerShell
venv\Scripts\Activate.ps1
```

## For Linux/Mac:

```bash
source venv/bin/activate
```

## Verify Activation:

After activation, you should see `(venv)` at the beginning of your command prompt:

```bash
(venv) user@User MINGW64 /u/Portfolio (main)
```

## Deactivate:

```bash
deactivate
```

