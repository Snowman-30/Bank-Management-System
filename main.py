import json
import random
import string
from pathlib import Path


class Bank:
    database = "data.json"
    dummydata = []  # temporary data

    @staticmethod
    def __update():  # Updates the final content in main json file
        with open(Bank.database, "w") as fs:
            fs.write(json.dumps(Bank.dummydata))

    @classmethod
    def __accountgenerate(cls):
        alpha = random.choices(string.ascii_letters, k=3)
        num = random.choices(string.digits, k=3)
        spchar = random.choices("!@#$%^&*", k=1)

        id = alpha + num + spchar
        random.shuffle(id)
        return "".join(id)

    try:
        if Path(database).exists:
            with open(database) as fs:
                dummydata = json.loads(fs.read())
        else:
            print("No such file Exists.")

    except Exception as err:
        print(f"Error : {err}")

    def Createaccount(self):
        info = {
            "Name": input("Enter your Name : "),
            "Age": int(input("Enter your Age : ")),
            "Email": input("Enter your email : "),
            "Pin": int(input("Enter your 4 digit Pin : ")),
            "AccountNo.": Bank.__accountgenerate(),
            "Balance": 0,
        }
        if info["Age"] < 18 and len(str(info["Pin"])) != 4:
            print("Sorry! Your account could not be created.")
        else:
            print("ACCOUNT CREATED SUCCESSFULLY!")
            for i in info:
                print(f"{i} : {info[i]}")
            print("Please note your Account number!!")

            Bank.dummydata.append(info)
            Bank.__update()

    def deposit(self):
        accnum = input("Please enter your Account Number : ")
        pin = int(input("Please enter your PIN : "))

        userdata = [
            i for i in Bank.dummydata if i["AccountNo."] == accnum and i["Pin"] == pin
        ]

        if userdata == False:
            print("Sorry! No data found.")

        else:
            amount = int(input("Enter Amount to be Deposited : "))
            if amount > 10000 and amount < 0:
                print(("Amount should be less than 10,000 and more than 0."))
            else:
                # In userdata, why does we need to use [0] to actually access the dictionary. Why can't we skip that?
                userdata[0]["Balance"] += amount
                Bank.__update()
                print("AMOUNT DEPOSITED SUCCESSFULLY!")
                print(f"Current balance : {userdata[0]["Balance"]}")

    def withdraw(self):
        accnum = input("Please enter your Account Number : ")
        pin = int(input("Please enter your PIN : "))

        userdata = [
            i for i in Bank.dummydata if i["AccountNo."] == accnum and i["Pin"] == pin
        ]

        if userdata == False:
            print("Sorry! No data found.")

        else:
            amount = int(input("Enter Amount to be Withdrawn : "))
            if userdata[0]["Balance"] < amount:
                print(("NOT ENOUGH BALANCE!!"))

            elif amount < 0:
                print("Amount cannnot be less than 0.")

            else:
                # In userdata, why does we need to use [0] to actually access the dictionary. Why can't we skip that?
                userdata[0]["Balance"] -= amount
                Bank.__update()
                print("AMOUNT WITHDRAWN SUCCESSFULLY!")
                print(f"Current balance : {userdata[0]["Balance"]}")

    def Showdetails(self):
        accnum = input("Please enter your Account Number : ")
        pin = int(input("Please enter your PIN : "))

        userdata = [
            i for i in Bank.dummydata if i["AccountNo."] == accnum and i["Pin"] == pin
        ]
        print("Your information : \n\n")
        for i in userdata[0]:
            print(f"{i} : {userdata[0][i]}")

    def update(self):
        accnum = input("Please enter your Account Number : ")
        pin = int(input("Please enter your PIN : "))

        userdata = [
            i for i in Bank.dummydata if i["AccountNo."] == accnum and i["Pin"] == pin
        ]

        if userdata == False:
            print("No Data Exists!")

        else:
            print(
                "Fill the details you want to Update, leave empty if you don't wish to make any changes."
            )
            newdummydata = {
                "Name": input("Enter new Name: "),
                "Email": input("Enter new Email: "),
                "Pin": input("Enter new Pin: "),
            }

            if newdummydata["Name"] == "":
                newdummydata["Name"] = userdata[0]["Name"]
            if newdummydata["Email"] == "":
                newdummydata["Email"] = userdata[0]["Email"]
            if newdummydata["Pin"] == "":
                newdummydata["Pin"] = userdata[0]["Pin"]

            newdummydata["Age"] = userdata[0]["Age"]
            newdummydata["AccountNo."] = userdata[0]["AccountNo."]
            newdummydata["Balance"] = userdata[0]["Balance"]

            if type(newdummydata["Pin"]) == str:
                newdummydata["Pin"] = int(newdummydata["Pin"])

            for value in newdummydata:
                if newdummydata[value] == userdata[0][value]:
                    continue
                else:
                    userdata[0][value] = newdummydata[value]

        Bank.__update()
        print("DETAILS UPDATED SUCCESSFULLY !!")

    def deleteaccount(self):
        accnum = input("Please enter your Account Number : ")
        pin = int(input("Please enter your PIN : "))

        userdata = [
            i for i in Bank.dummydata if i["AccountNo."] == accnum and i["Pin"] == pin
        ]

        if userdata == False:
            print("No Data Exists!")
        else:
            response = input("Enter y/n to Forever Delete your Account or discard : ")
            if response == "n" or "N":
                print("Process Discarded.")
            else:
                index = Bank.dummydata.index(userdata[0])
                Bank.dummydata.pop(index)
                print("ACCOUNT DELETED SUCCESSFULLY!")
                Bank.__update()


user = Bank()

print("Press 1 for Creating an Account.")
print("Press 2 for Depositing in your Account.")
print("Press 3 for withdrawing from your Account.")
print("Press 4 to view Details of your Account.")
print("Press 5 for Updating Information of your Account.")
print("Press 6 for Deleting your Account.")

check = int(input("\nEnter your response : "))

if check == 1:
    user.Createaccount()

if check == 2:
    user.deposit()

if check == 3:
    user.withdraw()

if check == 4:
    user.Showdetails()

if check == 5:
    user.update()

if check == 6:
    user.deleteaccount()
