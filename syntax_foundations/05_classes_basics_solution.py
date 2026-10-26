class BankAccount:
    bank_name = "First Python Bank"   # class attribute — shared by every account

    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance          # instance attribute — unique per account

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self.balance += amount
        return self.balance

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if amount > self.balance:
            raise ValueError(f"Insufficient funds: balance is {self.balance}, tried to withdraw {amount}")
        self.balance -= amount
        return self.balance

    def __repr__(self):
        # Not asked for, but a habit worth building now — see Chapter 1.
        return f"BankAccount(owner={self.owner!r}, balance={self.balance!r})"


def main():
    alice = BankAccount("Alice", balance=100)
    bob = BankAccount("Bob")   # uses the default balance=0

    alice.deposit(50)
    print(alice)                       # BankAccount(owner='Alice', balance=150)

    bob.deposit(20)
    bob.withdraw(5)
    print(bob)                         # BankAccount(owner='Bob', balance=15)

    # Class attribute: shared across instances, accessible via either the
    # class itself or any instance.
    print(BankAccount.bank_name)              # First Python Bank
    print(alice.bank_name)                    # First Python Bank
    print(alice.bank_name is bob.bank_name)   # True — same string object

    try:
        bob.withdraw(1000)
    except ValueError as e:
        print(e)                        # Insufficient funds: balance is 15, tried to withdraw 1000


if __name__ == "__main__":
    main()
