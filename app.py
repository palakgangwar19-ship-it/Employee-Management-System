
import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date

# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Employee Management System",
    layout="wide"
)

# =====================================
# 2. CUSTOM CSS
# =====================================

st.markdown("""
<style>
.stApp {
    background-color: #F4F7FB;
}
[data-testid="stSidebar"] {
    background-color: #14243A;
}
[data-testid="stSidebar"] * {
    color: white;
}
h1, h2, h3 {
    color: #14243A;
}
div[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 10px;
}
.stButton button {
    background-color: #1E5AA8;
    color: white;
    border-radius: 6px;
}
//* Select Menu - Black Text and White Background */

[data-testid="stSidebar"] [data-testid="stSelectbox"] div[data-baseweb="select"] {
    background-color: white !important;
    color: black !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] div[data-baseweb="select"] * {
    color: black !important;
    background-color: white !important;
}

[data-baseweb="popover"] {
    background-color: white !important;
}

[data-baseweb="popover"] * {
    color: black !important;
}

[role="listbox"] {
    background-color: white !important;
}

[role="option"] {
    color: black !important;
    background-color: white !important;
}

[role="option"]:hover {
    color: black !important;
    background-color: #E6F0FA !important;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# 3. DATABASE CONNECTION
# =====================================

def get_connection():

    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="employee_management_system"
    )


# =====================================
# 4. FETCH DATA FUNCTION
# =====================================

def fetch_data(query, params=None):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(query, params or ())
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# =====================================
# 5. EXECUTE QUERY FUNCTION
# =====================================

def execute_query(query, params=None):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(query, params or ())
        connection.commit()

    finally:
        cursor.close()
        connection.close()


# =====================================
# 6. EMPLOYEE DATA FUNCTION
# =====================================

def get_employees():

    return fetch_data("""
        SELECT employee_id, first_name, last_name
        FROM employees
        ORDER BY employee_id
    """)


def employee_name(employee_id):

    employees = get_employees()

    for emp in employees:

        if emp["employee_id"] == employee_id:

            return (
                str(emp["employee_id"]) + " - " +
                emp["first_name"] + " " +
                (emp["last_name"] or "")
            )

    return str(employee_id)


def get_departments():

    return fetch_data("""
        SELECT department_id, department_name
        FROM departments
        ORDER BY department_id
    """)


# =====================================
# 7. SIDEBAR MENU
# =====================================

st.sidebar.title("EMPLOYEE MANAGEMENT")
st.sidebar.markdown("---")

menu = st.sidebar.selectbox(
    "Select Menu",
    [
        "Dashboard",
        "Employee Management",
        "Department Management",
        "Salary Management",
        "Attendance Management",
        "Leave Management"
    ]
)

st.sidebar.markdown("---")
st.sidebar.write("Database: MySQL")
st.sidebar.write("Technology: Python and Streamlit")
st.sidebar.write("Project: AIPA")


# =====================================
# 8. DASHBOARD
# =====================================

if menu == "Dashboard":

    st.title("Employee Management Dashboard")

    try:

        employees = fetch_data(
            "SELECT COUNT(*) AS total FROM employees"
        )[0]["total"]

        departments = fetch_data(
            "SELECT COUNT(*) AS total FROM departments"
        )[0]["total"]

        attendance = fetch_data(
            "SELECT COUNT(*) AS total FROM attendance"
        )[0]["total"]

        leaves = fetch_data(
            "SELECT COUNT(*) AS total FROM leave_records"
        )[0]["total"]

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Employees", employees)
        col2.metric("Total Departments", departments)
        col3.metric("Attendance Records", attendance)
        col4.metric("Leave Records", leaves)

        st.markdown("---")

        st.subheader("Employee Details")

        data = fetch_data("""
            SELECT
                e.employee_id,
                e.first_name,
                e.last_name,
                e.job_title,
                d.department_name,
                e.phone,
                e.status
            FROM employees e
            LEFT JOIN departments d
            ON e.department_id = d.department_id
            ORDER BY e.employee_id
        """)

        st.dataframe(
            pd.DataFrame(data),
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Department Wise Employee Count")

        department_data = fetch_data("""
            SELECT
                d.department_name,
                COUNT(e.employee_id) AS total_employees
            FROM departments d
            LEFT JOIN employees e
            ON d.department_id = e.department_id
            GROUP BY d.department_id, d.department_name
        """)

        if department_data:

            df = pd.DataFrame(department_data)

            st.bar_chart(
                df.set_index("department_name")
            )

    except Exception as e:

        st.error("Database Error: " + str(e))


# =====================================
# 9. EMPLOYEE MANAGEMENT
# =====================================

elif menu == "Employee Management":

    st.title("Employee Management")

    action = st.selectbox(
        "Choose Action",
        [
            "Add Employee",
            "View Employees",
            "Update Employee",
            "Delete Employee"
        ]
    )

    try:

        departments = get_departments()

        department_ids = [
            d["department_id"] for d in departments
        ]

        # ---------------------------------
        # ADD EMPLOYEE
        # ---------------------------------

        if action == "Add Employee":

            st.subheader("Add New Employee")

            if not departments:

                st.warning("First add a department.")

            else:

                with st.form("add_employee"):

                    first = st.text_input("First Name")
                    last = st.text_input("Last Name")

                    gender = st.selectbox(
                        "Gender",
                        ["Male", "Female", "Other"]
                    )

                    phone = st.text_input("Phone Number")
                    email = st.text_input("Email")

                    hire_date = st.date_input(
                        "Hire Date",
                        value=date.today()
                    )

                    job = st.text_input("Job Title")

                    department = st.selectbox(
                        "Department",
                        department_ids,
                        format_func=lambda x: next(
                            d["department_name"]
                            for d in departments
                            if d["department_id"] == x
                        )
                    )

                    status = st.selectbox(
                        "Employee Status",
                        ["Active", "Inactive"]
                    )

                    submit = st.form_submit_button(
                        "Add Employee"
                    )

                    if submit:

                        if not first.strip() or not phone.strip():

                            st.error(
                                "First Name and Phone are required."
                            )

                        else:

                            execute_query("""
                                INSERT INTO employees
                                (
                                    first_name,
                                    last_name,
                                    gender,
                                    phone,
                                    email,
                                    hire_date,
                                    job_title,
                                    department_id,
                                    status
                                )
                                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                            """, (
                                first,
                                last,
                                gender,
                                phone,
                                email or None,
                                hire_date,
                                job,
                                department,
                                status
                            ))

                            st.success(
                                "Employee added successfully!"
                            )

        # ---------------------------------
        # VIEW EMPLOYEES
        # ---------------------------------

        elif action == "View Employees":

            st.subheader("All Employee Records")

            data = fetch_data("""
                SELECT
                    e.employee_id,
                    e.first_name,
                    e.last_name,
                    e.gender,
                    e.phone,
                    e.email,
                    e.hire_date,
                    e.job_title,
                    d.department_name,
                    e.status
                FROM employees e
                LEFT JOIN departments d
                ON e.department_id = d.department_id
                ORDER BY e.employee_id
            """)

            st.dataframe(
                pd.DataFrame(data),
                use_container_width=True,
                hide_index=True
            )

        # ---------------------------------
        # UPDATE EMPLOYEE
        # ---------------------------------

        elif action == "Update Employee":

            employees = get_employees()

            if not employees:

                st.info("No employees found.")

            else:

                ids = [
                    e["employee_id"] for e in employees
                ]

                emp_id = st.selectbox(
                    "Select Employee",
                    ids,
                    format_func=employee_name
                )

                emp = fetch_data(
                    "SELECT * FROM employees WHERE employee_id=%s",
                    (emp_id,)
                )[0]

                with st.form("update_employee"):

                    first = st.text_input(
                        "First Name",
                        value=emp["first_name"]
                    )

                    last = st.text_input(
                        "Last Name",
                        value=emp["last_name"] or ""
                    )

                    gender_options = [
                        "Male", "Female", "Other"
                    ]

                    gender = st.selectbox(
                        "Gender",
                        gender_options,
                        index=(
                            gender_options.index(emp["gender"])
                            if emp["gender"] in gender_options
                            else 0
                        )
                    )

                    phone = st.text_input(
                        "Phone Number",
                        value=emp["phone"] or ""
                    )

                    email = st.text_input(
                        "Email",
                        value=emp["email"] or ""
                    )

                    hire_date = st.date_input(
                        "Hire Date",
                        value=emp["hire_date"] or date.today()
                    )

                    job = st.text_input(
                        "Job Title",
                        value=emp["job_title"] or ""
                    )

                    if departments:

                        department = st.selectbox(
                            "Department",
                            department_ids,
                            index=(
                                department_ids.index(
                                    emp["department_id"]
                                )
                                if emp["department_id"] in department_ids
                                else 0
                            ),
                            format_func=lambda x: next(
                                d["department_name"]
                                for d in departments
                                if d["department_id"] == x
                            )
                        )

                    else:

                        department = None
                        st.warning("No departments available.")

                    status_options = ["Active", "Inactive"]

                    status = st.selectbox(
                        "Employee Status",
                        status_options,
                        index=(
                            status_options.index(emp["status"])
                            if emp["status"] in status_options
                            else 0
                        )
                    )

                    update = st.form_submit_button(
                        "Update Employee"
                    )

                    if update:

                        if not first.strip() or not phone.strip():

                            st.error(
                                "First Name and Phone are required."
                            )

                        elif department is None:

                            st.error("Add a department first.")

                        else:

                            execute_query("""
                                UPDATE employees
                                SET
                                    first_name=%s,
                                    last_name=%s,
                                    gender=%s,
                                    phone=%s,
                                    email=%s,
                                    hire_date=%s,
                                    job_title=%s,
                                    department_id=%s,
                                    status=%s
                                WHERE employee_id=%s
                            """, (
                                first,
                                last,
                                gender,
                                phone,
                                email or None,
                                hire_date,
                                job,
                                department,
                                status,
                                emp_id
                            ))

                            st.success(
                                "Employee updated successfully!"
                            )

        # ---------------------------------
        # DELETE EMPLOYEE
        # ---------------------------------

        elif action == "Delete Employee":

            employees = get_employees()

            if employees:

                ids = [
                    e["employee_id"] for e in employees
                ]

                emp_id = st.selectbox(
                    "Select Employee to Delete",
                    ids,
                    format_func=employee_name
                )

                confirm = st.checkbox(
                    "I confirm that I want to delete this employee."
                )

                if st.button("Delete Employee"):

                    if confirm:

                        try:

                            execute_query("""
                                DELETE FROM employees
                                WHERE employee_id=%s
                            """, (emp_id,))

                            st.success(
                                "Employee deleted successfully!"
                            )

                        except mysql.connector.IntegrityError:

                            st.error(
                                "This employee has salary, attendance "
                                "or leave records. Delete related records "
                                "first before deleting the employee."
                            )

                    else:

                        st.warning(
                            "Please confirm before deleting."
                        )

            else:

                st.info("No employees available.")

    except Exception as e:

        st.error("Error: " + str(e))


# =====================================
# 10. DEPARTMENT MANAGEMENT
# =====================================

elif menu == "Department Management":

    st.title("Department Management")

    action = st.selectbox(
        "Choose Action",
        [
            "Add Department",
            "View Departments",
            "Delete Department"
        ]
    )

    try:

        # ADD DEPARTMENT

        if action == "Add Department":

            st.subheader("Add New Department")

            with st.form("add_department"):

                name = st.text_input("Department Name")
                location = st.text_input("Location")

                submit = st.form_submit_button(
                    "Add Department"
                )

                if submit:

                    if name.strip():

                        execute_query("""
                            INSERT INTO departments
                            (department_name, location)
                            VALUES (%s,%s)
                        """, (name, location))

                        st.success(
                            "Department added successfully!"
                        )

                    else:

                        st.error("Enter department name.")

        # VIEW DEPARTMENTS

        elif action == "View Departments":

            st.subheader("Department Records")

            data = fetch_data("""
                SELECT * FROM departments
                ORDER BY department_id
            """)

            st.dataframe(
                pd.DataFrame(data),
                use_container_width=True,
                hide_index=True
            )

        # DELETE DEPARTMENT

        elif action == "Delete Department":

            departments = get_departments()

            if departments:

                ids = [
                    d["department_id"] for d in departments
                ]

                dept_id = st.selectbox(
                    "Select Department",
                    ids,
                    format_func=lambda x: next(
                        d["department_name"]
                        for d in departments
                        if d["department_id"] == x
                    )
                )

                confirm = st.checkbox(
                    "Confirm department deletion."
                )

                if st.button("Delete Department"):

                    if confirm:

                        try:

                            execute_query("""
                                DELETE FROM departments
                                WHERE department_id=%s
                            """, (dept_id,))

                            st.success(
                                "Department deleted successfully!"
                            )

                        except mysql.connector.IntegrityError:

                            st.error(
                                "This department has employees assigned. "
                                "Reassign those employees before deleting."
                            )

                    else:

                        st.warning("Please confirm deletion.")

            else:

                st.info("No departments found.")

    except Exception as e:

        st.error("Error: " + str(e))


# =====================================
# 11. SALARY MANAGEMENT
# =====================================

elif menu == "Salary Management":

    st.title("Salary Management")

    action = st.selectbox(
        "Choose Action",
        [
            "Add Salary",
            "View Salaries",
            "Delete Salary"
        ]
    )

    try:

        employees = get_employees()

        ids = [
            e["employee_id"] for e in employees
        ]

        # ADD SALARY

        if action == "Add Salary":

            if not employees:

                st.warning("First add employees.")

            else:

                with st.form("add_salary"):

                    emp_id = st.selectbox(
                        "Select Employee",
                        ids,
                        format_func=employee_name
                    )

                    basic = st.number_input(
                        "Basic Salary",
                        min_value=0.0
                    )

                    allowance = st.number_input(
                        "Allowances",
                        min_value=0.0
                    )

                    deduction = st.number_input(
                        "Deductions",
                        min_value=0.0
                    )

                    month = st.date_input(
                        "Salary Month",
                        value=date.today().replace(day=1)
                    )

                    submit = st.form_submit_button(
                        "Add Salary"
                    )

                    if submit:

                        if deduction > basic + allowance:

                            st.error(
                                "Deductions cannot exceed total salary."
                            )

                        else:

                            execute_query("""
                                INSERT INTO salaries
                                (
                                    employee_id,
                                    basic_salary,
                                    allowances,
                                    deductions,
                                    salary_month
                                )
                                VALUES (%s,%s,%s,%s,%s)
                            """, (
                                emp_id,
                                basic,
                                allowance,
                                deduction,
                                month
                            ))

                            st.success(
                                "Salary record added successfully!"
                            )

        # VIEW SALARIES

        elif action == "View Salaries":

            st.subheader("Salary Records")

            data = fetch_data("""
                SELECT
                    s.salary_id,
                    e.first_name,
                    e.last_name,
                    s.basic_salary,
                    s.allowances,
                    s.deductions,
                    (
                        s.basic_salary +
                        s.allowances -
                        s.deductions
                    ) AS net_salary,
                    s.salary_month
                FROM salaries s
                INNER JOIN employees e
                ON s.employee_id = e.employee_id
                ORDER BY s.salary_id
            """)

            st.dataframe(
                pd.DataFrame(data),
                use_container_width=True,
                hide_index=True
            )

        # DELETE SALARY

        elif action == "Delete Salary":

            records = fetch_data(
                "SELECT * FROM salaries"
            )

            if records:

                salary_ids = [
                    r["salary_id"] for r in records
                ]

                salary_id = st.selectbox(
                    "Select Salary ID",
                    salary_ids
                )

                confirm = st.checkbox(
                    "Confirm salary deletion."
                )

                if st.button("Delete Salary"):

                    if confirm:

                        execute_query("""
                            DELETE FROM salaries
                            WHERE salary_id=%s
                        """, (salary_id,))

                        st.success(
                            "Salary record deleted!"
                        )

                    else:

                        st.warning("Please confirm deletion.")

            else:

                st.info("No salary records found.")

    except Exception as e:

        st.error("Error: " + str(e))


# =====================================
# 12. ATTENDANCE MANAGEMENT
# =====================================

elif menu == "Attendance Management":

    st.title("Attendance Management")

    action = st.selectbox(
        "Choose Action",
        [
            "Mark Attendance",
            "View Attendance",
            "Delete Attendance"
        ]
    )

    try:

        employees = get_employees()

        ids = [
            e["employee_id"] for e in employees
        ]

        # MARK ATTENDANCE

        if action == "Mark Attendance":

            if not employees:

                st.warning("First add employees.")

            else:

                with st.form("mark_attendance"):

                    emp_id = st.selectbox(
                        "Select Employee",
                        ids,
                        format_func=employee_name
                    )

                    att_date = st.date_input(
                        "Attendance Date",
                        value=date.today()
                    )

                    status = st.selectbox(
                        "Attendance Status",
                        ["Present", "Absent", "Half Day"]
                    )

                    submit = st.form_submit_button(
                        "Save Attendance"
                    )

                    if submit:

                        existing = fetch_data("""
                            SELECT attendance_id
                            FROM attendance
                            WHERE employee_id=%s
                            AND attendance_date=%s
                        """, (emp_id, att_date))

                        if existing:

                            st.error(
                                "Attendance already exists "
                                "for this employee on this date."
                            )

                        else:

                            execute_query("""
                                INSERT INTO attendance
                                (
                                    employee_id,
                                    attendance_date,
                                    attendance_status
                                )
                                VALUES (%s,%s,%s)
                            """, (
                                emp_id,
                                att_date,
                                status
                            ))

                            st.success(
                                "Attendance saved successfully!"
                            )

        # VIEW ATTENDANCE

        elif action == "View Attendance":

            st.subheader("Attendance Records")

            data = fetch_data("""
                SELECT
                    a.attendance_id,
                    e.first_name,
                    e.last_name,
                    a.attendance_date,
                    a.attendance_status
                FROM attendance a
                INNER JOIN employees e
                ON a.employee_id = e.employee_id
                ORDER BY a.attendance_date DESC
            """)

            st.dataframe(
                pd.DataFrame(data),
                use_container_width=True,
                hide_index=True
            )

        # DELETE ATTENDANCE

        elif action == "Delete Attendance":

            records = fetch_data(
                "SELECT * FROM attendance"
            )

            if records:

                att_ids = [
                    r["attendance_id"] for r in records
                ]

                att_id = st.selectbox(
                    "Select Attendance ID",
                    att_ids
                )

                confirm = st.checkbox(
                    "Confirm attendance deletion."
                )

                if st.button("Delete Attendance"):

                    if confirm:

                        execute_query("""
                            DELETE FROM attendance
                            WHERE attendance_id=%s
                        """, (att_id,))

                        st.success(
                            "Attendance deleted successfully!"
                        )

                    else:

                        st.warning("Please confirm deletion.")

            else:

                st.info("No attendance records found.")

    except Exception as e:

        st.error("Error: " + str(e))


# =====================================
# 13. LEAVE MANAGEMENT
# =====================================

elif menu == "Leave Management":

    st.title("Leave Management")

    action = st.selectbox(
        "Choose Action",
        [
            "Apply Leave",
            "View Leave Records",
            "Update Leave Status",
            "Delete Leave"
        ]
    )

    try:

        employees = get_employees()

        ids = [
            e["employee_id"] for e in employees
        ]

        # APPLY LEAVE

        if action == "Apply Leave":

            if not employees:

                st.warning("First add employees.")

            else:

                with st.form("apply_leave"):

                    emp_id = st.selectbox(
                        "Select Employee",
                        ids,
                        format_func=employee_name
                    )

                    leave_type = st.selectbox(
                        "Leave Type",
                        [
                            "Casual Leave",
                            "Sick Leave",
                            "Earned Leave"
                        ]
                    )

                    start = st.date_input(
                        "Start Date",
                        value=date.today()
                    )

                    end = st.date_input(
                        "End Date",
                        value=date.today()
                    )

                    reason = st.text_area(
                        "Leave Reason"
                    )

                    submit = st.form_submit_button(
                        "Apply Leave"
                    )

                    if submit:

                        if end < start:

                            st.error(
                                "End date cannot be before start date."
                            )

                        elif not reason.strip():

                            st.error(
                                "Please enter leave reason."
                            )

                        else:

                            execute_query("""
                                INSERT INTO leave_records
                                (
                                    employee_id,
                                    leave_type,
                                    start_date,
                                    end_date,
                                    reason,
                                    leave_status
                                )
                                VALUES (%s,%s,%s,%s,%s,%s)
                            """, (
                                emp_id,
                                leave_type,
                                start,
                                end,
                                reason,
                                "Pending"
                            ))

                            st.success(
                                "Leave application submitted!"
                            )

        # VIEW LEAVE RECORDS

        elif action == "View Leave Records":

            st.subheader("Leave Records")

            data = fetch_data("""
                SELECT
                    l.leave_id,
                    e.first_name,
                    e.last_name,
                    l.leave_type,
                    l.start_date,
                    l.end_date,
                    l.reason,
                    l.leave_status
                FROM leave_records l
                INNER JOIN employees e
                ON l.employee_id = e.employee_id
                ORDER BY l.leave_id
            """)

            st.dataframe(
                pd.DataFrame(data),
                use_container_width=True,
                hide_index=True
            )

        # UPDATE LEAVE STATUS

        elif action == "Update Leave Status":

            records = fetch_data(
                "SELECT * FROM leave_records"
            )

            if records:

                leave_ids = [
                    r["leave_id"] for r in records
                ]

                leave_id = st.selectbox(
                    "Select Leave ID",
                    leave_ids
                )

                current = next(
                    r for r in records
                    if r["leave_id"] == leave_id
                )

                statuses = [
                    "Pending",
                    "Approved",
                    "Rejected"
                ]

                with st.form("update_leave"):

                    new_status = st.selectbox(
                        "Leave Status",
                        statuses,
                        index=statuses.index(
                            current["leave_status"]
                        )
                    )

                    submit = st.form_submit_button(
                        "Update Status"
                    )

                    if submit:

                        execute_query("""
                            UPDATE leave_records
                            SET leave_status=%s
                            WHERE leave_id=%s
                        """, (
                            new_status,
                            leave_id
                        ))

                        st.success(
                            "Leave status updated successfully!"
                        )

            else:

                st.info("No leave records found.")

        # DELETE LEAVE

        elif action == "Delete Leave":

            records = fetch_data(
                "SELECT * FROM leave_records"
            )

            if records:

                leave_ids = [
                    r["leave_id"] for r in records
                ]

                leave_id = st.selectbox(
                    "Select Leave ID",
                    leave_ids
                )

                confirm = st.checkbox(
                    "Confirm leave deletion."
                )

                if st.button("Delete Leave"):

                    if confirm:

                        execute_query("""
                            DELETE FROM leave_records
                            WHERE leave_id=%s
                        """, (leave_id,))

                        st.success(
                            "Leave record deleted successfully!"
                        )

                    else:

                        st.warning("Please confirm deletion.")

            else:

                st.info("No leave records found.")

    except Exception as e:

        st.error("Error: " + str(e))


# =====================================
# 14. FOOTER
# =====================================

st.markdown("---")

st.markdown("""
<div style="text-align:center; color:#555;">
Employee Management System |
Developed using Python, Streamlit and MySQL
</div>
""", unsafe_allow_html=True)
