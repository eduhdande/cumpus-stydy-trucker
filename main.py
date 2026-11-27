from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Campus Study Tracker")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
BASE_DIR = Path(__file__).resolve().parent

COURSES = [
"Bachelor of Commerce (B.Com)", "Bachelor of Business Management", "Bachelor of Economics",
"Bachelor of Economics and Finance", "Bachelor of Economics and Mathematics", "Bachelor of Economics and Statistics",
"Bachelor of Procurement and Supplies Management", "Bachelor of Enterprise Management",
"Bachelor of Science in Entrepreneurship", "Bachelor of Science in Human Resource Management",
"Bachelor of Business Information Technology", "Bachelor of Science in Finance and Accounting",
"Bachelor of Education (Arts)", "Bachelor of Education (Science)", "Bachelor of Technology Education",
"Master of Business Administration", "Doctor of Philosophy in Business Administration", "Postgraduate Diploma in Education",
"Diploma in Business Management", "Certificate in Business Management",
"Bachelor of Science in Information Technology", "Bachelor of Science in Computer Science",
"Bachelor of Science in Software Engineering", "Bachelor of Science in Computer Systems Engineering",
"Bachelor of Science in Mathematics and Computer Science", "Bachelor of Science in Information Science",
"Bachelor of Science in Statistics", "Bachelor of Science in Applied Statistics", "Bachelor of Science in Actuarial Science",
"Bachelor of Science in Financial Engineering", "Bachelor of Science (General)", "Bachelor of Science in Analytical Chemistry",
"Bachelor of Science in Industrial Chemistry", "Bachelor of Science in Data Science and Analytics",
"Bachelor of Science in Forensic Science", "Bachelor of Science in Textile Technology",
"Bachelor of Science in Fashion Design and Textile Technology", "Diploma in Information Technology",
"Bachelor of Science in Nursing", "Bachelor of Science in Clinical Medicine and Community Health",
"Bachelor of Science in Community Health and Development", "Bachelor of Science in Medical Biotechnology",
"Bachelor of Science in Civil Engineering", "Bachelor of Technology in Mechanical Engineering",
"Bachelor of Technology in Medical Engineering", "Bachelor of Technology in Electronics and Computer Engineering",
"Bachelor of Telecommunication and Information Engineering", "Bachelor of Technology in Instrumentation and Control Engineering",
"Diploma in Architecture", "Diploma in Building Construction", "Diploma in Civil Engineering",
"Diploma in Electrical and Electronics Engineering", "Diploma in Mechanical Engineering", "Diploma in Quantity Surveying"
]

UNITS_MAP = {
 "Bachelor of Business Information Technology": {
   "Introduction to Programming": ["Variables", "Loops", "Functions", "Arrays"],
   "Database Systems": ["ER Diagrams", "SQL Queries", "Normalization"],
   "Communication Skills": ["Essay Writing", "Presentation", "Report Writing"],
   "Business Mathematics": ["Algebra", "Statistics", "Probability"]
 },
 "Bachelor of Science in Information Technology": {
   "Introduction to Programming": ["Variables", "Loops", "Functions"],
   "Web Development": ["HTML", "CSS", "JavaScript"],
   "Computer Networks": ["OSI Model", "IP Addressing", "Routing"]
 },
 "Bachelor of Science in Computer Science": {
   "Data Structures": ["Arrays", "Linked Lists", "Trees", "Graphs"],
   "Operating Systems": ["Processes", "Memory", "File Systems"]
 },
 "Bachelor of Commerce (B.Com)": {
   "Principles of Accounting": ["Journal Entries", "Ledger", "Trial Balance"],
   "Business Law": ["Contract Law", "Company Law"]
 },
 "Bachelor of Science in Nursing": {
   "Anatomy and Physiology": ["Cells", "Heart", "Digestive System"],
   "Fundamentals of Nursing": ["Vital Signs", "Hygiene", "Patient Care"]
 }
}

GENERIC_UNITS = ["Unit 1 - Introduction", "Unit 2 - Core Concepts", "Unit 3 - Advanced Topics", "Unit 4 - Revision"]
GENERIC_TOPICS = ["General Topic 1 - Introduction", "General Topic 2 - Main Concepts", "General Topic 3 - Revision"]

saved: list[dict] = []

class SaveData(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    course: str = Field(min_length=1, max_length=200)
    unit: str = Field(min_length=1, max_length=200)
    topic: str = Field(min_length=1, max_length=200)

@app.get("/courses")
def get_courses(): return COURSES

@app.get("/units/{course}")
def get_units(course: str):
    units = UNITS_MAP.get(course)
    if units is None:
        return GENERIC_UNITS
    return list(units.keys())

@app.get("/topics")
def get_topics(course: str, unit: str):
    topics = UNITS_MAP.get(course, {}).get(unit)
    if topics is None:
        return GENERIC_TOPICS
    return topics

@app.post("/save")
def save(d: SaveData):
    d.name = d.name.strip()
    d.course = d.course.strip()
    d.unit = d.unit.strip()
    d.topic = d.topic.strip()
    if d.course not in COURSES:
        raise HTTPException(status_code=400, detail="This course is not in the KyU course list")
    if d.course in UNITS_MAP:
        topics = UNITS_MAP.get(d.course, {}).get(d.unit)
        if topics is None or d.topic not in topics:
            raise HTTPException(status_code=400, detail="Please select a valid unit and topic")
    saved.append({**d.model_dump(), "done": False})
    return {"message": "Saved"}

@app.get("/saved")
def get_saved(): return saved

@app.post("/finish/{index}")
def finish(index: int):
    if not 0 <= index < len(saved):
        raise HTTPException(status_code=404, detail="Saved item not found")
    saved[index]["done"] = not saved[index]["done"]
    return {"message": "finished"}

@app.get("/", include_in_schema=False)
def index():
    return FileResponse(BASE_DIR / "index.html")