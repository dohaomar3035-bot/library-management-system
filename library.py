from datetime import date, timedelta


class User:
    def __init__(self, user_id: int, username: str, password: str, role: str, status: str = "active"):
        self.user_id = user_id
        self.username = username
        self.password = password
        self.role = role
        self.status = status

    def verify_password(self, password: str) -> bool:
        return self.status == "active" and self.password == password


class Book:
    def __init__(self, book_id: int, title: str, author: str, category: str, status: str = "available"):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.category = category
        self.status = status

    def is_available(self) -> bool:
        return self.status == "available"


class Loan:
    def __init__(self, loan_id: int, member_id: int, book_id: int, borrow_date: date, due_date: date, status: str = "active"):
        self.loan_id = loan_id
        self.member_id = member_id
        self.book_id = book_id
        self.borrow_date = borrow_date
        self.due_date = due_date
        self.status = status

    def is_overdue(self) -> bool:
        return self.status == "active" and date.today() > self.due_date


class AuthController:
    def __init__(self, users: list[User]):
        self.users = users
        self.current_user: User | None = None

    def validate_credentials(self, username: str, password: str) -> bool:
        if not username.strip() or not password.strip():
            return False
        for user in self.users:
            if user.username == username.strip() and user.verify_password(password):
                self.current_user = user
                return True
        return False


class SearchController:
    def __init__(self, books: list[Book]):
        self.books = books

    def search_books(self, keyword: str, search_by: str = "title") -> list[Book]:
        term = keyword.strip().lower()
        if not term:
            return []
        results = []
        for book in self.books:
            field_value = getattr(book, search_by, book.title).lower()
            if term in field_value:
                results.append(book)
        return results


class BorrowController:
    def __init__(self, books: list[Book], loans: list[Loan]):
        self.books = books
        self.loans = loans

    def calculate_due_date(self, borrow_date: date, days: int = 14) -> date:
        return borrow_date + timedelta(days=days)

    def borrow_book(self, member_id: int, book_id: int) -> tuple[bool, str]:
        book = next((b for b in self.books if b.book_id == book_id), None)
        if not book:
            return False, "Book not found."
        if not book.is_available():
            return False, "Book is currently unavailable."

        loan_id = len(self.loans) + 1
        borrow_date = date.today()
        due_date = self.calculate_due_date(borrow_date)
        loan = Loan(loan_id, member_id, book_id, borrow_date, due_date)
        self.loans.append(loan)
        book.status = "borrowed"
        return True, f"Borrowed successfully. Loan ID: {loan_id}, Due Date: {due_date}"

    def return_book(self, loan_id: int) -> tuple[bool, str]:
        loan = next((l for l in self.loans if l.loan_id == loan_id and l.status == "active"), None)
        if not loan:
            return False, "Active loan not found."

        book = next((b for b in self.books if b.book_id == loan.book_id), None)
        loan.status = "returned"
        if book:
            book.status = "available"
        return True, "Book returned successfully."


def main() -> None:
    users = [
        User(1, "admin", "1234", "Admin"),
        User(2, "doha", "pass123", "Member"),
    ]
    books = [
        Book(1, "Software Engineering", "Ian Sommerville", "SE"),
        Book(2, "Web Engineering", "Doha Al-Astal", "Web"),
    ]
    loans: list[Loan] = []

    auth = AuthController(users)
    search = SearchController(books)
    borrow_ctrl = BorrowController(books, loans)

    while True:
        print("\n=== Library Management System ===")
        print("1. Login")
        print("2. Search Books")
        print("3. Borrow Book")
        print("4. Return Book")
        print("5. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            u = input("Username: ")
            p = input("Password: ")
            if auth.validate_credentials(u, p):
                print(f"Welcome, {auth.current_user.username} ({auth.current_user.role})")
            else:
                print("Invalid credentials.")
        elif choice == "2":
            by = input("Search by (title/author/category): ").strip() or "title"
            kw = input("Keyword: ")
            found = search.search_books(kw, by)
            if not found:
                print("No books found.")
            for b in found:
                print(f"[{b.book_id}] {b.title} - {b.author} ({b.status})")
        elif choice == "3":
            member_id = int(input("Member ID: "))
            book_id = int(input("Book ID: "))
            ok, msg = borrow_ctrl.borrow_book(member_id, book_id)
            print(msg)
        elif choice == "4":
            loan_id = int(input("Loan ID: "))
            ok, msg = borrow_ctrl.return_book(loan_id)
            print(msg)
        elif choice == "5":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
    
