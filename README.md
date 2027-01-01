
# AI-Driven Student Performance Prediction System

**Student Name:** Siddharth Tiwari  
**Roll No.:** 2500500700044  
**Course:** MBA (Finance & IT), 3rd Semester — AKTU  
**Project:** IBM AI / PBEL Internship  

---

## About This Project
Hi! I am an MBA student specializing in Finance and IT. Coming from a management background rather than a pure computer science background, my goal with this project was to solve a practical real-world problem using AI in a way that actual teachers and students can easily understand and use.

In most colleges, teachers only find out a student is struggling *after* the final exam results come out. By then, it is too late to help. In Finance, we always rely on **early risk detection** instead of waiting for a loss to happen. I applied the same idea to education: this web application takes a student's current study habits, predicts their expected final exam score in advance, flags their risk level, and suggests practical ways to improve before exams arrive.

---

## What the Application Does

I designed the app with **two separate views**—just like real-world apps (such as Facebook or banking apps) never confuse normal users with backend technical details:

### 1. Student & Teacher Prediction Page (`/`)
This is the clean, easy-to-use main screen where anyone can test a student profile:
- **Simple Inputs:** Enter an optional student name and adjust sliders for 6 everyday factors:
  1. Daily Study Hours
  2. Class Attendance (%)
  3. Previous Exam Score (%)
  4. Assignments Completed (%)
  5. Average Sleep per Night
  6. Extracurricular Activities (Yes / No)
- **Quick Demo Buttons:** Includes 3 ready-made profiles (*High Performer*, *Average Student*, and *At-Risk Student*) so anyone can test the app in one click during a presentation.
- **Instant Score & Risk Alert:** Shows the predicted exam percentage (0–100%), expected grade (`A+` to `F`), standing, and a color-coded risk badge (**Low Risk**, **Moderate Risk**, or **High Risk**).
- **What-If Improvement Tip:** Works like a quick scenario check—showing how much a student's score could increase if they add a bit more daily study time or improve attendance.
- **Personalized Study Advice:** Points out the exact habit holding the student back (for example, low attendance or poor sleep) and gives simple action steps.
- **Recent Predictions & Excel Export:** Automatically saves every prediction in a live history table at the bottom of the page, with a one-click **Download CSV** button so teachers can open the records directly in Microsoft Excel.

### 2. Password-Protected Admin Portal (`/admin/`)
This section is meant strictly for faculty, management, and project evaluators:
- **AI Model Diagnostics (Admin Only):** Keeps all technical AI numbers off the student page and shows them neatly inside the admin dashboard—including which AI model is currently active, the dataset size (500 student records), input factors used, and the model accuracy comparison table.
- **Complete Prediction History:** Lets faculty view every saved student record with timestamps, inputs, predicted scores, and risk levels.
- **Search & Risk Filtering:** Teachers can search by student name or filter records (for example, viewing only **High Risk** students who need urgent mentoring).
- **Bulk CSV Export:** Admins can select specific student records and export them to a `.csv` file for Excel reporting.

---

## How the Prediction Works (In Simple Words)
Instead of writing manual "if-else" rules, I trained the computer using a dataset of **500 students** (created realistically to protect real student privacy):
- **80% Learning / 20% Testing:** The computer learned patterns from 400 students and was tested fairly on 100 unseen students to make sure it actually understood the patterns rather than memorizing answers.
- **Comparing Two Models:** The system automatically tested two well-known forecasting methods and picked the winner:

| Model Tested | Accuracy Score (R² Score) | Average Error (MAE) | Large-Error Check (RMSE) | Result |
| :--- | :---: | :---: | :---: | :---: |
| **Linear Regression** | **87.5% (0.8753)** | **±3.47 marks** | **4.08 marks** | **Selected & Active** |
| Random Forest | 83.5% (0.8349) | ±3.84 marks | 4.70 marks | Evaluated |

*What this means:* On average, the active model predicts a student's final exam score within roughly **±3.5 marks** of the actual result. If a college replaces `data/student_performance.csv` with its own real student spreadsheet, the system can retrain automatically without changing the website.

---

## Built With
- **Web App & Database:** Python, Django, SQLite
- **AI & Data Handling:** Scikit-Learn, Pandas, NumPy, Joblib
- **Frontend Design:** HTML, CSS, JavaScript

---

## How to Run on Your Computer

1. **Download the project:**
   ```bash
   git clone [https://github.com/Aniazad/student-performance-prediction-ai.git](https://github.com/Aniazad/student-performance-prediction-ai.git)
   cd student-performance-prediction-ai
