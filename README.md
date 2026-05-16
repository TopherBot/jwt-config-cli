# jwt-config-cli

A **tiny** command‑line utility that:

1. Loads a configuration file (`config.yaml` or `config.json`) validated by **Pydantic**.
2. Uses the configuration to sign a JSON Web Token (JWT) with **HS256**.
3. Prints the JWT to stdout – perfect for CI, automation, or local testing.

## Features
- Strict, type‑checked config using Pydantic.
- One‑line command: `python -m jwt_config_cli <config-path>`
- No external services; pure Python.
- Minimal dependencies: `pydantic`, `pyjwt`, `pyyaml`.

## Installation
```bash
# Clone the repo (or copy the files) and install dependencies
pip install pydantic pyjwt pyyaml
```

## Usage
Create a config file, for example `config.yaml`:
```yaml
secret_key: supersecretkey123
exp_seconds: 3600
payload:
  sub: user@example.com
  role: admin
```
Then run:
```bash
python -m jwt_config_cli config.yaml
```
The signed JWT will be printed to the console.

## License
MIT – see the source file header for details.
