from database import create_tables
from gym import (
    add_plan,
    view_plans,
    register_member,
    view_members,
    collect_fee,
    view_payments,
    expiry_alerts
)

def main():
    create_tables()

    while True:
        print("\n========================================")
        print("         GYM MANAGEMENT SYSTEM")
        print("========================================")
        print("1. Add Membership Plan")
        print("2. View Membership Plans")
        print("3. Register Gym Member")
        print("4. View All Members")
        print("5. Collect Membership Fee")
        print("6. View Payment History")
        print("7. Membership Expiry Alerts")
        print("8. Exit")

        choice = input("Enter Your Choice (1-8): ").strip()

        if choice == "1":
            add_plan()
        elif choice == "2":
            view_plans()
        elif choice == "3":
            register_member()
        elif choice == "4":
            view_members()
        elif choice == "5":
            collect_fee()
        elif choice == "6":
            view_payments()
        elif choice == "7":
            expiry_alerts()
        elif choice == "8":
            print("Thank You for Using Gym Management System!")
            break
        else:
            print("Invalid Choice! Please Select 1 to 8.")

if __name__ == "__main__":
    main()