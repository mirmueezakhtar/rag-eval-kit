"""Writes examples/docs and examples/questions.jsonl: a made up university handbook with questions.

Questions use other words than the text on purpose (car / vehicle, fine / penalty), like real users do.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
DOCS = {
    "admissions.md": """# Admissions

## Who can apply

Applicants for BS programs need at least 60% marks in intermediate or an equivalent qualification. Students with A-Level results must submit an IBCC equivalence certificate. Candidates who are waiting for their final result can apply with a hope certificate.

## Entry test

The entry test has 100 multiple choice questions and lasts two hours. There is no negative marking. The test score counts for 50% of the merit, intermediate marks for 40% and matric marks for 10%.

## Documents

Bring the original CNIC or B-Form, six passport size photographs, and attested copies of all certificates. Missing documents can be handed in until the end of the second teaching week.

## Cancelling an admission

A student who withdraws before classes start gets the full tuition fee back. Until the 7th day of classes the refund is 100%, from the 8th to the 15th day it is 50%, and after that nothing is returned. The admission fee is never refunded.
""",
    "fees.md": """# Fees and scholarships

## Payment

The semester fee is paid through any HBL branch or online with the voucher number. The last date is the Friday of the third week. A late fee of Rs 200 per day is charged after the last date.

## Installments

Students can split the semester fee into two installments. The request goes to the accounts office with a signed form from a parent or guardian. The second half is due before the midterm exams.

## Merit scholarship

Students with a semester GPA of 3.7 or higher get a 25% tuition waiver in the next semester. The top student of each batch gets a 100% waiver. Scholarship holders must take at least 15 credit hours.

## Need based support

The need based fund covers up to half of the tuition for families with a monthly income below Rs 80,000. Applications open in September and need the last three salary slips and a utility bill.

## Siblings

When two or more brothers or sisters study here at the same time, the younger ones get 15% off the tuition fee.
""",
    "exams.md": """# Examinations

## Attendance rule

A student with less than 75% attendance in a course is not allowed to sit in its final exam and gets an F with the remark "short attendance". Medical leave counts only with a certificate from a registered doctor.

## Grading

Quizzes count for 10%, assignments for 10%, the midterm for 30% and the final exam for 50% of a theory course. In lab courses the final viva has 40%. A grade of A needs 85 marks, the pass mark is 50.

## Rechecking

Students who disagree with a result can ask for rechecking within seven days of the announcement. It costs Rs 500 per paper. Rechecking covers totals and unmarked answers, the answers are not graded again.

## Missed midterm

A makeup midterm is only possible for a death in the close family, hospital admission or official university travel. The application must reach the head of department within three days.

## Unfair means

Using a mobile phone in the exam hall leads to cancellation of the paper. Bringing written material is punished with an F in the course. A second case goes to the disciplinary committee and can end in expulsion.

## Improving grades

A course with a grade of C or lower can be repeated. Both attempts stay on the transcript but only the better grade is used in the CGPA.
""",
    "hostel.md": """# Hostels

## Rooms

There are four hostels, two for men and two for women. First year students share a room with two others. Students in their final year can ask for a single room, which costs Rs 12,000 more per semester.

## Timings

The gates close at 10 pm, on Fridays and Saturdays at 11 pm. Residents who will come back later need written permission from the warden before 5 pm of the same day.

## Mess

The mess serves breakfast from 7 to 9 am, lunch from 12:30 to 2:30 pm and dinner from 7 to 9 pm. The monthly bill is Rs 14,500. Whoever is away for more than five days in a row can have the mess charges paused by telling the mess manager one day earlier.

## Not allowed

Electric heaters, irons and cooking plates are not allowed in the rooms because of the fire risk. Ironing rooms are on every floor. Pets are not permitted.

## Guests

Parents can visit in the lounge every day between 4 and 7 pm. Overnight guests are not allowed.

## Leaving the hostel

A resident who moves out must inform the warden 30 days earlier, otherwise the security deposit of Rs 10,000 is kept.
""",
    "library.md": """# Library

## Hours

The library is open from 8 am to 9 pm on working days and from 9 am to 5 pm on Saturdays. It is closed on Sundays. During the exam weeks it stays open until midnight.

## Borrowing

Undergraduates can borrow four books for 14 days. Teachers can take ten books for a whole semester. A loan can be extended twice if nobody has reserved the book.

## Late and lost books

The penalty for a late book is Rs 10 per day. A lost book must be replaced with the same edition, or paid with double the current price.

## Reference section

Dictionaries, standards and final year project reports can only be read inside the library. Copies of up to 20 pages are allowed at Rs 5 per page.

## Online resources

IEEE Xplore, ACM and SpringerLink open without a login on the campus network. From home, connect to the VPN first and sign in with the university email.
""",
    "it-services.md": """# IT services

## Accounts

Every student gets a university email and a portal login in the first week. The first password is the CNIC number without dashes and must be changed at the first login.

## Forgotten password

Reset the password at the self service page with the registered mobile number. If the number has changed, visit the IT helpdesk in Block C, room 12, with the student card.

## Wi-Fi

Connect to the network PAF-Student and sign in with the portal login. Each student can register two devices. The speed limit is 10 Mbps per device, and torrents are blocked.

## Software

Microsoft Office, MATLAB and JetBrains IDEs are free for students with the university email. Licenses end 30 days after graduation.

## Lab rules

Food and drinks are not allowed in the computer labs. Computers are wiped every night, so save your work on a USB stick or in the cloud.
""",
    "fyp.md": """# Final year project

## Starting

A project needs a group of two or three students and a supervisor from the department. Students can register once they have passed 90 credit hours. The proposal defence is in the fourth week of the seventh semester.

## Meetings

Groups meet their supervisor at least once every two weeks and keep signed minutes. Groups with fewer than six meetings in a semester are not allowed to present.

## Evaluation

The proposal has 10%, the mid evaluation 30%, the final presentation 40% and the report 20% of the marks. External examiners from industry join the final presentation.

## Report

The report is written in Times New Roman 12 with 1.5 line spacing. The similarity index must stay below 19%, and no single source may pass 5%. Two printed copies and a USB stick go to the library.

## Changing the topic

The topic can be changed once, not later than the mid evaluation, and the supervisor and coordinator must both agree.
""",
    "transport.md": """# Transport and parking

## Buses

University buses run on six routes from Haripur, Abbottabad, Taxila and Wah. The first bus leaves at 6:45 am and the last one goes back at 5:30 pm. A semester pass costs Rs 22,000.

## Lost pass

A new bus pass is printed at the transport office for Rs 300. Bring a photo and the fee slip.

## Private vehicles

Students can park motorcycles near Gate 2 and cars in Lot B. A sticker is required, it is free and valid for one year. Wrongly parked vehicles are locked, and the owner pays Rs 1,000 to get them released.

## Exam days

On exam days an extra bus leaves the campus at 7:30 pm on the Haripur and Abbottabad routes.
""",
}
QUESTIONS = [
    ("What percentage do I need in intermediate to apply?", "admissions.md", "at least 60% marks in intermediate"),
    ("I did A-Levels, which certificate is required?", "admissions.md", "IBCC equivalence certificate"),
    ("My final result is not announced yet, may I still apply?", "admissions.md", "apply with a hope certificate"),
    ("Are marks deducted for wrong answers in the entry test?", "admissions.md", "no negative marking"),
    ("How is merit calculated?", "admissions.md", "test score counts for 50% of the merit"),
    ("How many photos should I bring for admission?", "admissions.md", "six passport size photographs"),
    ("How much money is returned if I leave on the 10th day?", "admissions.md", "from the 8th to the 15th day it is 50%"),
    ("Do I get the admission fee back?", "admissions.md", "admission fee is never refunded"),
    ("Which bank accepts the semester fee?", "fees.md", "any HBL branch"),
    ("What is the fine for paying the fee after the deadline?", "fees.md", "late fee of Rs 200 per day"),
    ("Can I pay the fee in two parts?", "fees.md", "split the semester fee into two installments"),
    ("What GPA is needed for a scholarship?", "fees.md", "semester GPA of 3.7 or higher"),
    ("What does the batch topper receive?", "fees.md", "top student of each batch gets a 100% waiver"),
    ("My family is poor, is there financial help?", "fees.md", "need based fund covers up to half of the tuition"),
    ("Is there a discount when my brother also studies here?", "fees.md", "younger ones get 15% off"),
    ("What happens if my attendance is 70 percent?", "exams.md", "less than 75% attendance"),
    ("Is a medical certificate accepted for absences?", "exams.md", "certificate from a registered doctor"),
    ("How much weight does the midterm have?", "exams.md", "the midterm for 30%"),
    ("What are the passing marks?", "exams.md", "the pass mark is 50"),
    ("How many marks for an A grade?", "exams.md", "grade of A needs 85 marks"),
    ("I think my paper was marked wrong, what can I do?", "exams.md", "ask for rechecking within seven days"),
    ("What does rechecking cost?", "exams.md", "Rs 500 per paper"),
    ("I was in hospital during the midterm, can I take it again?", "exams.md", "makeup midterm is only possible"),
    ("What is the punishment for using a phone in the exam?", "exams.md", "leads to cancellation of the paper"),
    ("Which grades can be improved by repeating the course?", "exams.md", "grade of C or lower can be repeated"),
    ("How many roommates do first year students have?", "hostel.md", "share a room with two others"),
    ("How much extra is a single room?", "hostel.md", "Rs 12,000 more per semester"),
    ("When does the hostel gate close at the weekend?", "hostel.md", "Fridays and Saturdays at 11 pm"),
    ("Whom do I ask for permission to return late at night?", "hostel.md", "written permission from the warden"),
    ("What time is dinner?", "hostel.md", "dinner from 7 to 9 pm"),
    ("Can I stop the mess bill while I am at home?", "hostel.md", "mess charges paused"),
    ("Am I allowed to use a heater in my room?", "hostel.md", "Electric heaters, irons and cooking plates are not allowed"),
    ("When can my parents visit me?", "hostel.md", "between 4 and 7 pm"),
    ("How do I get my hostel deposit back when moving out?", "hostel.md", "inform the warden 30 days earlier"),
    ("Is the library open on Sunday?", "library.md", "closed on Sundays"),
    ("How late can I study in the library during exams?", "library.md", "stays open until midnight"),
    ("How many books can a BS student borrow?", "library.md", "borrow four books for 14 days"),
    ("What is the fine for returning a book late?", "library.md", "Rs 10 per day"),
    ("I lost a library book, what now?", "library.md", "replaced with the same edition"),
    ("Can I take an old FYP report home?", "library.md", "can only be read inside the library"),
    ("How do I open IEEE papers from home?", "library.md", "connect to the VPN first"),
    ("What is my first portal password?", "it-services.md", "CNIC number without dashes"),
    ("I forgot my password and have a new phone number", "it-services.md", "visit the IT helpdesk in Block C, room 12"),
    ("How many devices can I connect to the Wi-Fi?", "it-services.md", "register two devices"),
    ("Is MATLAB free for students?", "it-services.md", "MATLAB and JetBrains IDEs are free"),
    ("Do files stay on the lab computers?", "it-services.md", "Computers are wiped every night"),
    ("How many students can be in an FYP group?", "fyp.md", "group of two or three students"),
    ("How many credit hours before I can start the final project?", "fyp.md", "passed 90 credit hours"),
    ("How often must we meet the supervisor?", "fyp.md", "at least once every two weeks"),
    ("What is the allowed plagiarism percentage?", "fyp.md", "similarity index must stay below 19%"),
    ("Which font is used in the report?", "fyp.md", "Times New Roman 12"),
    ("Can we switch to another FYP idea?", "fyp.md", "topic can be changed once"),
    ("When does the last bus go home?", "transport.md", "last one goes back at 5:30 pm"),
    ("What is the price of the bus pass?", "transport.md", "semester pass costs Rs 22,000"),
    ("Where can I leave my car?", "transport.md", "cars in Lot B"),
    ("My bike was locked by security, how do I get it back?", "transport.md", "pays Rs 1,000 to get them released"),
    ("Is there a bus after an evening exam?", "transport.md", "extra bus leaves the campus at 7:30 pm"),
    # answers that live in two places
    ("Which fines are charged per day?", "", ["late fee of Rs 200 per day", "Rs 10 per day"]),
    ("What needs the approval of the warden?", "hostel.md", ["written permission from the warden", "inform the warden 30 days earlier"]),
    ("What happens to students caught cheating once and twice?", "exams.md", ["punished with an F in the course", "disciplinary committee"]),
]

if __name__ == "__main__":
    (HERE / "docs").mkdir(exist_ok=True)
    for name, text in DOCS.items():
        (HERE / "docs" / name).write_text(text, encoding="utf-8")
    with open(HERE / "questions.jsonl", "w", encoding="utf-8") as fh:
        for q, doc, ev in QUESTIONS:
            fh.write(json.dumps({"question": q, "doc": doc, "evidence": ev}, ensure_ascii=False) + "\n")
