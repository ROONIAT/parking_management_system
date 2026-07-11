# parking_management_system
A robust and efficient web-based **Parking Management System** developed using the Django framework. This application is designed to streamline parking operations, including real-time vehicle entry/exit tracking, slot availability management, and automated billing calculation.



## Sections

*   [Features](#features)
*   [Project Structure](#project-structure)
*   [How It Works](#how-it-works)
*   [How to Run](#how-to-run)
*   [Contributors](#contributors)

## Features

- Real-time parking capacity display
- Vehicle location registration
- Role-based access control for different users:
  - Owner
  ![demo](owner.gif)

  - Operator
  ![demo](operator.gif)

  - Manager
  ![demo](manager.gif)

  - Admin 
    - using django admin panel
- Create, edit, and archive users
- Operator shift management
- Various reports based on vehicle traffic, vehicle type, and time range
- Daily, weekly, and monthly reporting for:
  - Revenue
  - Entry/exit count
  - Space occupancy
  - Operator performance
- Vehicle traffic analytics by vehicle type, date range, and other filters
- Customer parking duration tracking
- Digital receipt generation for every transaction


## Project Structure
```text

parking_management_system/
├── parking/                   
│   ├── migrations/             
│   ├── static/parking/ 
│   ├── templates/                  
│   │   ├── admin/
│   │   └── parking/               
│   │       ├── manager/  
│   │       ├── owner/   
│   │       └── operator/
│   ├── templatetags/           
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── parking_management/         
├── static/                     
│   └── css/          
├── .gitignore
├── db.sqlite3
├── manage.py
└── README.md
‍‍‍‍‍‍‍‍
```

## How It Works

### Shift Management:
 The Manager creates and assigns operator shifts, ensuring that parking operations are covered by active personnel.
### Vehicle Entry: 
 The operator registers an incoming vehicle by entering its plate and type (car/motorcycle). The system assigns the entry time.
### Tracking: 
 The system monitors the slot status in real-time.
### Vehicle Exit: 
 The operator registers the exit. The system calculates the total fee based on the stored tariff rules, displays the total cost, and generates a digital receipt.
### Reporting: 
 Owners can access the dashboard to pull financial, traffic, and performance reports.


## How to Run
To get the project up and running on your local machine, follow these steps:

### 1. Install Dependencies
```bash
pip install jdatetime
pip install django-bootstrap-datepicker-plus
```

### 2. Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Create Admin Account
```bash
python manage.py createsuperuser
```

### 4.Run the Server
```bash
python manage.py runserver
```
Open your browser and navigate to http://127.0.0.1:8000/.

Note: To access the Owner, Manager, or Operator panels, ensure you have created the corresponding user accounts via the Django Admin panel . Assign the appropriate roles to these accounts so they can access their respective dashboards.

## Contributors 
- Tara Mohammadi ([GitHub](https://github.com/tramohammadi))  ([Hamgit](https://hamgit.ir/tara.mhmmdii))
- Hosna Bahramnejad ([GitHub](https://github.com/hosnabahramnejad))  ([Hamgit](https://hamgit.ir/hosnabahramnejad))
- Roonia Talebi ([GitHub](https://github.com/ROONIAT))  ([Hamgit](https://hamgit.ir/roonia2021))