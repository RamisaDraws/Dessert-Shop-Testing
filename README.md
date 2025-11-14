# Food Ordering System - Automated Testing Project

![Test on Ubuntu](../../actions/workflows/test-ubuntu.yml/badge.svg)
![Test on Windows](../../actions/workflows/test-windows.yml/badge.svg)

## Description

A web-based dessert shop ordering system that allows customers to browse the menu, add items to their cart, and calculate the total bill including discounts and taxes. The system features automated testing using Selenium WebDriver with continuous integration across multiple platforms.

## Features

- Interactive menu with 8 dessert items
- Shopping cart functionality
- Automatic price calculation with SST (6%)
- Late evening discount (50% off)
- Comprehensive automated testing suite
- Cross-platform CI/CD with GitHub Actions

## Application Interface

### Home Page - Menu
![Menu Interface](home.png)
![View Item](details.png)

The home page displays all available dessert items with and images. Customers can view product details and add items to their cart.

### Checkout Page - Cart
![Cart Interface](checkout.png)

The cart page shows selected items, quantities, subtotal, SST, available discounts, and the grand total.

## Technology Stack

### Frontend
- HTML5, CSS3, JavaScript
- Bootstrap for responsive design
- jQuery for AJAX operations

### Backend
- PHP 8.4 (Built-in development server)
- MySQL 8.0 / MariaDB 11.4 (Database)

### Testing & CI/CD
- **Selenium WebDriver** - Browser automation
- **Python 3.11** - Test scripting
- **unittest** - Test framework
- **GitHub Actions** - Continuous integration
- **Cross-platform testing** - Ubuntu 22.04 & Windows Server 2025

## Test Suite

The automated test suite includes:
- **10 comprehensive test cases** covering various order scenarios
- **Automatic cart management** (add/remove items)
- **Price calculation verification** (including discounts and taxes)
- **Screenshot capture** for passed and failed tests
- **CSV-driven testing** for easy test case management

### Test Execution

Tests run automatically on:
- **Ubuntu 24.04** with MySQL 8.0 service container
- **Windows Server 2025** with MariaDB 11.4

Both platforms use:
- Chrome for Testing (Stable)
- ChromeDriver (Auto-detected)
- Headless browser mode for CI

## Project Structure

```
.
├── fos/                          # Web application
│   ├── admin/                    # Admin files
│   │   └── db_connect.php       # Database connection
│   ├── assets/                   # Images, CSS, JS
│   ├── database/                 # SQL schema
│   │   └── fos_db.sql           # Database dump
│   ├── index.php                 # Main entry point
│   ├── home.png                  # Menu screenshot
│   └── checkout.png              # Cart screenshot
├── .github/workflows/            # CI/CD workflows
│   ├── test-ubuntu.yml          # Ubuntu test workflow
│   └── test-windows.yml         # Windows test workflow
├── test1.py                      # Selenium test script
├── test_cases.csv                # Test case data
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## Running Tests Locally

### Prerequisites
- Python 3.11+
- Chrome browser
- ChromeDriver
- PHP 8.x with mysqli extension
- MySQL/MariaDB

### Setup

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd <your-repo-name>
```

2. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up database**
```bash
mysql -u root -e "CREATE DATABASE fos_db;"
mysql -u root fos_db < fos/database/fos_db.sql
```

4. **Start PHP server**
```bash
cd fos
php -S localhost:8000
```

5. **Run tests** (in another terminal)
```bash
python test1.py
```

## CI/CD Workflows

### Ubuntu Workflow (`test-ubuntu.yml`)
- **Runner:** ubuntu-22.04
- **Database:** MySQL 8.0 (service container)
- **User:** root (no password)
- **Features:** Cached Chrome installation for faster builds

### Windows Workflow (`test-windows.yml`)
- **Runner:** windows-latest (Server 2025)
- **Database:** MariaDB 11.4 (via ankane/setup-mariadb)
- **User:** runneradmin (no password)
- **Features:** Combined PHP server + test execution step

Both workflows:
- ✅ Timeout after 30 minutes
- ✅ Upload test screenshots as artifacts
- ✅ Manual trigger via `workflow_dispatch`

## Test Results

Test results are available in:
- Console output with pass/fail status
- Screenshots (automatically uploaded as artifacts)
- Detailed error logs for debugging

### Success Criteria
- All 10 test cases must pass
- Correct calculation of subtotal, SST, discounts, and grand total
- Proper cart management functionality

## Database Configuration

The application uses cross-platform database connection with automatic fallback:

1. **Windows (MariaDB):** `runneradmin @ 127.0.0.1`
2. **Ubuntu (MySQL):** `root @ 127.0.0.1`
3. **Local XAMPP:** `root @ localhost`

See `fos/admin/db_connect.php` for implementation details.

## Contributing

This is an academic project for **SWE30009 Software Testing and Reliability**. 

## License

This project is for educational purposes only.

## Acknowledgments

- Tutorial 7 materials from SWE30009
- Selenium WebDriver documentation
- GitHub Actions documentation
- PHP and MySQL communities
