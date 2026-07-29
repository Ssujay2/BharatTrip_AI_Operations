# BharatTrip AI Operations Dashboard

## Overview

This project was developed as part of the BharatTrip AI Operations Associate Take-Home Assignment.

The application helps reconcile refund records between the Support and Finance teams, identify mismatched records, monitor pending refunds and customer escalations, and provide a simple refund status lookup for customers.

---

## Features

- Refund reconciliation between Support and Finance trackers
- KPI Dashboard
- AI Operations Summary
- Reconciliation analytics and charts
- Pending Refund monitoring
- Open Escalation tracking
- Search and Filters
- Download reconciliation report
- Refund Status Lookup using Ticket Number or Reference ID

---

## Tech Stack

- Python
- Streamlit
- Pandas
- NumPy
- Matplotlib
- OpenPyXL

---

## Project Structure

```
BharatTrip_AI_Operations/
│
├── app.py
├── reconciliation.py
├── requirements.txt
├── README.md
└── BharatTrip_Refund_Data.xlsx
```

---

## Installation

Clone the repository

```bash
git clone https://github.com/Ssujay2/BharatTrip_AI_Operations.git
```

Go to the project folder

```bash
cd BharatTrip_AI_Operations/data
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
streamlit run app.py
```

---

## Prototype

The application performs the following tasks:

- Reads refund data from Excel
- Reconciles Support and Finance records
- Calculates operational KPIs
- Identifies missing refund records
- Tracks pending refunds
- Displays operational analytics
- Allows customers to enter a Ticket Number or Reference ID to check the current refund status

---

## Future Improvements

- Database integration
- User authentication
- Email and SMS notifications
- Automatic status updates
- Integration with live refund systems

---

## Author

**S Sujay**

GitHub: https://github.com/Ssujay2
