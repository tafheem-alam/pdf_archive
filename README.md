### PDF Archive

PDF Archive app to create and download PDF A A3 Doc same as PDF

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch develop
bench install-app pdf_archive
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/pdf_archive
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

# PDF Archive App

## System Requirements (Ubuntu)

This app requires the following system packages:

sudo apt update
sudo apt install -y ghostscript qpdf libqpdf-dev

## Python Requirements

Installed automatically via:

bench setup requirements

Dependencies are defined in:
apps/pdf_archive/requirements.txt

### License

mit
