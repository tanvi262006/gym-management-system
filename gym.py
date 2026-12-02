from datetime import datetime, timedelta
from database import get_connection

# ==========================================
# 1. MEMBERSHIP PLANS
# ==========================================
def add_plan():
    print("\n--- Add Membership Plan ---")
    plan_name = input("Enter Plan Name (e.g., Monthly, Quarterly, Annual): ").strip()
    if not plan_name:
        print("Plan name is required.")
        return

    try:
        duration = int(input("Enter Duration in Months (e.g., 1, 3, 12): "))
        fee = float(input("Enter Plan Fee: "))
        if duration <= 0 or fee < 0:
            print("Duration must be at least 1 month and fee cannot be negative.")
            return
    except ValueError:
        print("Please enter valid numeric values.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO plans (plan_name, duration_months, fee)
            VALUES (%s, %s, %s)
            RETURNING plan_id
        """, (plan_name, duration, fee))

        plan_id = cur.fetchone()[0]
        conn.commit()
        print("Membership Plan Added Successfully! Plan ID:", plan_id)

    except Exception as e:
        conn.rollback()
        print("Error Adding Plan:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


def view_plans():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("SELECT plan_id, plan_name, duration_months, fee FROM plans ORDER BY plan_id")
        records = cur.fetchall()
        print("\n--- Available Membership Plans ---")

        if not records:
            print("No membership plans found. Please add a plan first.")
        else:
            for p in records:
                print(f"Plan ID: {p[0]} | Name: {p[1]} | Duration: {p[2]} Month(s) | Fee: {p[3]:.2f}")

    except Exception as e:
        print("Error Viewing Plans:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 2. MEMBER REGISTRATION
# ==========================================
def register_member():
    print("\n--- Member Registration ---")
    name = input("Enter Member Name: ").strip()
    if not name:
        print("Member name is required.")
        return

    try:
        age = int(input("Enter Age: "))
        if age <= 0:
            print("Please enter a valid age.")
            return
    except ValueError:
        print("Please enter a valid numeric age.")
        return

    phone = input("Enter Phone Number: ").strip()

    try:
        plan_id = int(input("Enter Plan ID: "))
    except ValueError:
        print("Please enter a valid numeric Plan ID.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # Fetch plan duration
        cur.execute("SELECT plan_name, duration_months, fee FROM plans WHERE plan_id = %s", (plan_id,))
        plan = cur.fetchone()
        if not plan:
            print("Plan ID not found! Check available plans first.")
            return

        plan_name, duration_months, plan_fee = plan
        join_date = datetime.now().date()
        expiry_date = join_date + timedelta(days=30 * duration_months)

        cur.execute("""
            INSERT INTO members (name, age, phone, plan_id, join_date, expiry_date)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING member_id
        """, (name, age, phone, plan_id, join_date, expiry_date))

        member_id = cur.fetchone()[0]
        conn.commit()
        print("----------------------------------------")
        print("Member Registered Successfully!")
        print(f"Member ID   : {member_id}")
        print(f"Plan        : {plan_name} (Fee: {plan_fee:.2f})")
        print(f"Join Date   : {join_date}")
        print(f"Expiry Date : {expiry_date}")

    except Exception as e:
        conn.rollback()
        print("Error Registering Member:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


def view_members():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT m.member_id, m.name, m.age, m.phone, p.plan_name, m.join_date, m.expiry_date
            FROM members m
            LEFT JOIN plans p ON m.plan_id = p.plan_id
            ORDER BY m.member_id
        """)
        records = cur.fetchall()
        print("\n--- Registered Gym Members ---")

        if not records:
            print("No member records found.")
        else:
            for m in records:
                print(f"ID: {m[0]} | Name: {m[1]} | Age: {m[2]} | Phone: {m[3]} | Plan: {m[4] or 'None'} | Expiry: {m[6]}")

    except Exception as e:
        print("Error Viewing Members:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 3. FEE COLLECTION
# ==========================================
def collect_fee():
    print("\n--- Collect Membership Fee ---")
    try:
        member_id = int(input("Enter Member ID: "))
        plan_id = int(input("Enter Plan ID to Renew/Pay: "))
    except ValueError:
        print("Please enter valid numeric IDs.")
        return

    payment_mode = input("Enter Payment Mode (Cash/UPI/Card): ").strip().capitalize()
    if not payment_mode:
        payment_mode = "Cash"

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # Verify member exists
        cur.execute("SELECT name, expiry_date FROM members WHERE member_id = %s", (member_id,))
        member = cur.fetchone()
        if not member:
            print("Member ID not found!")
            return

        # Verify plan exists
        cur.execute("SELECT plan_name, duration_months, fee FROM plans WHERE plan_id = %s", (plan_id,))
        plan = cur.fetchone()
        if not plan:
            print("Plan ID not found!")
            return

        member_name, current_expiry, = member
        plan_name, duration_months, fee = plan

        # Extend from current expiry if still active, otherwise from today
        today = datetime.now().date()
        base_date = current_expiry if current_expiry and current_expiry > today else today
        new_expiry = base_date + timedelta(days=30 * duration_months)

        # Record payment
        cur.execute("""
            INSERT INTO payments (member_id, plan_id, amount_paid, payment_date, payment_mode)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING payment_id
        """, (member_id, plan_id, fee, today, payment_mode))
        payment_id = cur.fetchone()[0]

        # Update member's plan and new expiry date
        cur.execute("""
            UPDATE members
            SET plan_id = %s,
                expiry_date = %s
            WHERE member_id = %s
        """, (plan_id, new_expiry, member_id))

        conn.commit()
        print("----------------------------------------")
        print("Fee Collected Successfully! Receipt ID:", payment_id)
        print(f"Member          : {member_name}")
        print(f"Plan            : {plan_name}")
        print(f"Amount Paid     : {fee:.2f} ({payment_mode})")
        print(f"New Expiry Date : {new_expiry}")

    except Exception as e:
        conn.rollback()
        print("Error Collecting Fee:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


def view_payments():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT pay.payment_id, m.name, p.plan_name, pay.amount_paid, pay.payment_date, pay.payment_mode
            FROM payments pay
            JOIN members m ON pay.member_id = m.member_id
            LEFT JOIN plans p ON pay.plan_id = p.plan_id
            ORDER BY pay.payment_id DESC
        """)

        records = cur.fetchall()
        print("\n--- Payment History ---")
        if not records:
            print("No payment records found.")
        else:
            for r in records:
                print(f"Receipt ID: {r[0]} | Member: {r[1]} | Plan: {r[2]} | Amount: {r[3]:.2f} | Date: {r[4]} | Mode: {r[5]}")

    except Exception as e:
        print("Error Viewing Payments:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 4. MEMBERSHIP EXPIRY ALERTS
# ==========================================
def expiry_alerts():
    print("\n--- Membership Expiry Alerts (Expired or Expiring Within 7 Days) ---")
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        today = datetime.now().date()
        alert_limit = today + timedelta(days=7)

        cur.execute("""
            SELECT m.member_id, m.name, m.phone, p.plan_name, m.expiry_date
            FROM members m
            LEFT JOIN plans p ON m.plan_id = p.plan_id
            WHERE m.expiry_date <= %s
            ORDER BY m.expiry_date ASC
        """, (alert_limit,))

        records = cur.fetchall()
        if not records:
            print("All memberships are active! No upcoming expiries within 7 days.")
        else:
            for r in records:
                days_left = (r[4] - today).days
                if days_left < 0:
                    status = f"EXPIRED ({abs(days_left)} day(s) ago)"
                elif days_left == 0:
                    status = "EXPIRES TODAY"
                else:
                    status = f"Expiring in {days_left} day(s)"

                print(f"ID: {r[0]} | Name: {r[1]} | Phone: {r[2]} | Plan: {r[3]} | Expiry: {r[4]} -> {status}")

    except Exception as e:
        print("Error Fetching Expiry Alerts:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()