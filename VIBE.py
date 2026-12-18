#Stephaney Thomas
#CIS261
#VIBE Coding

import sys

try:
    import msvcrt
except ImportError:
    msvcrt = None

STUDENT_FILE = "student_grades.txt"


class EscapePressed(Exception):
    """Raised when ESC is pressed while entering text or selecting a menu option."""


def read_input(prompt):
    """Read input and treat ESC as a request to exit the program."""
    value = input(prompt)
    if value.strip().startswith("\x1b"):
        raise EscapePressed
    return value


def read_menu_choice():
    """Read one menu key, using ESC directly where the terminal supports it."""
    if msvcrt is not None:
        key = msvcrt.getwch()
        if key == "\x1b":
            raise EscapePressed
        return key

    try:
        import termios
        import tty

        if sys.stdin.isatty():
            fd = sys.stdin.fileno()
            previous_settings = termios.tcgetattr(fd)
            try:
                tty.setcbreak(fd)
                key = sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, previous_settings)
            if key == "\x1b":
                raise EscapePressed
            return key
    except (ImportError, OSError):
        pass

    return read_input("Choose an option (1-5): ").strip()


def calculate_average(scores):
    """Return the average of a student's three test scores."""
    return sum(scores) / len(scores)


def calculate_grade(average):
    """Convert an average score to a letter grade."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def read_score(test_number):
    """Prompt until a valid test score between 0 and 100 is entered."""
    while True:
        try:
            score = float(read_input(f"Enter Test {test_number} score (0-100): "))
        except ValueError:
            print("Please enter a number.")
            continue

        if 0 <= score <= 100:
            return score
        print("Score must be between 0 and 100.")


def collect_scores():
    return [read_score(test_number) for test_number in range(1, 4)]


def display_student(student_id, student=None):
    if student is None:
        student = student_id
        student_id = student["id"]
    name = student["name"]
    scores = [student["test1"], student["test2"], student["test3"]]
    average = student.get("average", calculate_average(scores))
    grade = student.get("grade", calculate_grade(average))
    scores_text = ", ".join(f"{score:.2f}" for score in scores)
    print(
        f"Student Name: {name} | Student ID: {student_id} | "
        f"Test Scores: {scores_text} | Average: {average:.2f} | "
        f"Grade: {grade}"
    )


def add_student(students):
    name = read_input("Enter student name: ").strip()
    if not name:
        print("Student name cannot be blank.")
        return

    student_id = read_input("Enter student ID: ").strip()
    if not student_id:
        print("Student ID cannot be blank.")
        return
    if any(student["id"] == student_id for student in students):
        print("That student ID is already in the records.")
        return

    test1, test2, test3 = collect_scores()
    average = calculate_average([test1, test2, test3])
    students.append(
        {
            "name": name,
            "id": student_id,
            "test1": test1,
            "test2": test2,
            "test3": test3,
            "average": average,
            "grade": calculate_grade(average),
        }
    )
    print(f"Record added for {name} (ID: {student_id}).")
    save_students(students)


def display_all_students(students):
    if not students:
        print("No student records yet.")
        return

    headers = ("Name", "ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = []
    for student in students:
        scores = [student["test1"], student["test2"], student["test3"]]
        average = student.get("average", calculate_average(scores))
        rows.append(
            (
                student["name"],
                student["id"],
                f"{scores[0]:.2f}",
                f"{scores[1]:.2f}",
                f"{scores[2]:.2f}",
                f"{average:.2f}",
                student.get("grade", calculate_grade(average)),
            )
        )

    widths = [
        max(len(str(header)), *(len(str(row[index])) for row in rows))
        for index, header in enumerate(headers)
    ]

    def format_row(row):
        return " | ".join(str(value).ljust(widths[index]) for index, value in enumerate(row))

    print(format_row(headers))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(format_row(row))


def display_class_statistics(students):
    if not students:
        print("No student records available.")
        return

    averages = [
        (
            student.get(
                "average",
                calculate_average([student["test1"], student["test2"], student["test3"]]),
            ),
            student["name"],
            student["id"],
        )
        for student in students
    ]
    highest = max(averages, key=lambda record: record[0])
    lowest = min(averages, key=lambda record: record[0])
    class_average = sum(record[0] for record in averages) / len(averages)

    print(f"Highest average: {highest[0]:.2f} ({highest[1]}, ID: {highest[2]})")
    print(f"Lowest average:  {lowest[0]:.2f} ({lowest[1]}, ID: {lowest[2]})")
    print(f"Class average:   {class_average:.2f}")


def search_student(students):
    name = read_input("Enter student name to search: ").strip()
    if not name:
        print("Student name cannot be blank.")
        return

    matches = [
        student
        for student in students
        if name.casefold() in student["name"].casefold()
    ]
    if not matches:
        print("Student not found.")
        return

    print(f"Found {len(matches)} matching student(s):")
    for student in matches:
        display_student(student)


def save_students(students):
    try:
        with open(STUDENT_FILE, "w", encoding="utf-8") as file:
            for student in students:
                scores = [
                    student["test1"],
                    student["test2"],
                    student["test3"],
                ]
                average = student.get("average", calculate_average(scores))
                grade = student.get("grade", calculate_grade(average))
                file.write(
                    "|".join(
                        [
                            student["name"],
                            str(student["id"]),
                            f"{float(student['test1']):.2f}",
                            f"{float(student['test2']):.2f}",
                            f"{float(student['test3']):.2f}",
                            f"{average:.2f}",
                            grade,
                        ]
                    )
                    + "\n"
                )
        print(f"Student records saved to {STUDENT_FILE}.")
    except OSError as error:
        print(f"Unable to save student records: {error}")


def load_students():
    students = []
    try:
        with open(STUDENT_FILE, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                row = line.rstrip("\r\n").split("|")
                if not row or not row[0]:
                    continue
                if len(row) != 7:
                    print(f"Skipping malformed record on line {line_number}.")
                    continue
                name, student_id, test1, test2, test3, saved_average, saved_grade = row
                try:
                    scores = [float(test1), float(test2), float(test3)]
                    average = float(saved_average)
                except ValueError:
                    print(f"Skipping invalid score on line {line_number}.")
                    continue
                if not all(0 <= score <= 100 for score in scores) or not 0 <= average <= 100:
                    print(f"Skipping out-of-range score on line {line_number}.")
                    continue
                if not name.strip() or not student_id.strip():
                    print(f"Skipping blank name or ID on line {line_number}.")
                    continue
                average = calculate_average(scores)
                students.append(
                    {
                        "name": name,
                        "id": student_id,
                        "test1": scores[0],
                        "test2": scores[1],
                        "test3": scores[2],
                        "average": average,
                        "grade": calculate_grade(average),
                    }
                )
    except FileNotFoundError:
        pass
    except OSError as error:
        print(f"Unable to load student records: {error}")
    return students


def main():
    students = load_students()
    while True:
        print("\nStudent Grade Records")
        print("1. Add Student")
        print("2. Display all students")
        print("3. Display class statistics")
        print("4. Search for a student")
        print("5. Save Records")
        print("Press ESC to exit")

        try:
            choice = read_menu_choice()
        except (EscapePressed, EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            save_students(students)
            break

        try:
            if choice == "1":
                add_student(students)
            elif choice == "2":
                display_all_students(students)
            elif choice == "3":
                display_class_statistics(students)
            elif choice == "4":
                search_student(students)
            elif choice == "5":
                save_students(students)
            else:
                print("Please choose a number from 1 to 5.")
        except (EscapePressed, EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            save_students(students)
            break

if __name__ == "__main__":
    main()