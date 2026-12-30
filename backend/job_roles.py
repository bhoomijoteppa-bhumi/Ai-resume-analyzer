"""
Job role requirements, technical skill catalog, action verbs, and sample
resume texts (used to generate real downloadable PDF files for testing)
for AI Resume Analyzer Using AI.
"""

from __future__ import annotations

# Exact 5 target job roles requested for the application
JOB_ROLES: dict[str, dict] = {
    "Web Developer": {
        "title": "Web Developer",
        "category": "Frontend & Web Engineering",
        "summary": (
            "Builds responsive, accessible, and interactive web applications using "
            "HTML, CSS, JavaScript, modern frontend frameworks, and RESTful APIs."
        ),
        "required_skills": [
            "HTML",
            "CSS",
            "JavaScript",
            "React",
            "Git",
            "REST API",
            "Responsive Design",
            "SQL",
        ],
        "preferred_skills": [
            "TypeScript",
            "Node.js",
            "Tailwind CSS",
            "Bootstrap",
            "Python",
            "Flask",
            "Testing",
            "Figma",
        ],
        "profile_text": (
            "web developer frontend backend responsive websites html html5 css css3 "
            "javascript es6 typescript react components hooks state management rest api "
            "integration git version control sql database ui ux accessibility cross browser "
            "optimization node.js tailwind css bootstrap python flask web performance deployment"
        ),
    },
    "Python Developer": {
        "title": "Python Developer",
        "category": "Backend & API Engineering",
        "summary": (
            "Designs scalable server-side applications, RESTful APIs, automation "
            "scripts, and database-driven backend systems using Python."
        ),
        "required_skills": [
            "Python",
            "Flask",
            "Django",
            "SQL",
            "REST API",
            "Git",
            "OOP",
            "SQLite",
        ],
        "preferred_skills": [
            "PostgreSQL",
            "FastAPI",
            "Docker",
            "Linux",
            "Unit Testing",
            "Pandas",
            "AWS",
            "CI/CD",
        ],
        "profile_text": (
            "python developer backend software engineer flask django fastapi restful apis "
            "object oriented programming oop sql sqlite postgresql database modeling orm "
            "unit testing pytest git docker linux automation scripting clean architecture "
            "pandas aws ci cd deployment"
        ),
    },
    "Data Analyst": {
        "title": "Data Analyst",
        "category": "Analytics & Business Intelligence",
        "summary": (
            "Transforms raw datasets into actionable business insights through SQL "
            "querying, statistical analysis, data cleaning, and interactive dashboards."
        ),
        "required_skills": [
            "Python",
            "SQL",
            "Excel",
            "Pandas",
            "Power BI",
            "Data Visualization",
            "Statistics",
            "Data Science",
        ],
        "preferred_skills": [
            "NumPy",
            "Tableau",
            "Matplotlib",
            "Seaborn",
            "Jupyter",
            "ETL",
            "PostgreSQL",
            "Git",
        ],
        "profile_text": (
            "data analyst data science business intelligence analytics sql queries joins "
            "aggregations python pandas numpy data cleaning exploratory data analysis eda "
            "statistics hypothesis testing power bi tableau dashboards excel pivot tables "
            "vlookup kpi reporting matplotlib seaborn jupyter etl data storytelling"
        ),
    },
    "AI/ML Engineer": {
        "title": "AI/ML Engineer",
        "category": "Artificial Intelligence & ML",
        "summary": (
            "Builds, evaluates, and deploys machine learning, deep learning, and NLP "
            "models into intelligent, data-driven software products."
        ),
        "required_skills": [
            "Python",
            "Machine Learning",
            "Data Science",
            "Scikit-Learn",
            "Pandas",
            "NumPy",
            "NLP",
            "Statistics",
        ],
        "preferred_skills": [
            "TensorFlow",
            "PyTorch",
            "Deep Learning",
            "spaCy",
            "SQL",
            "Flask",
            "Docker",
            "Git",
        ],
        "profile_text": (
            "ai ml engineer artificial intelligence machine learning data science deep learning "
            "neural networks python scikit learn sklearn tensorflow keras pytorch nlp spacy "
            "natural language processing tf idf feature engineering model training evaluation "
            "cross validation pandas numpy statistics probability flask api deployment docker git"
        ),
    },
    "Software Developer": {
        "title": "Software Developer",
        "category": "Core Software Engineering",
        "summary": (
            "Designs, codes, tests, and maintains reliable software applications using "
            "strong CS fundamentals, object-oriented languages, databases, and version control."
        ),
        "required_skills": [
            "Java",
            "Python",
            "C++",
            "C",
            "Data Structures",
            "OOP",
            "SQL",
            "Git",
        ],
        "preferred_skills": [
            "JavaScript",
            "REST API",
            "Linux",
            "Testing",
            "Docker",
            "Spring Boot",
            "MySQL",
            "Agile",
        ],
        "profile_text": (
            "software developer software engineer computer science java python c c++ "
            "data structures algorithms dsa object oriented programming oop sql mysql "
            "postgresql database design rest api git github testing debugging linux "
            "spring boot agile scrum system design problem solving clean code docker"
        ),
    },
}


# Canonical skill catalog grouped by domain category.
SKILL_CATALOG: dict[str, dict] = {
    # Programming Languages
    "Python": {"category": "Programming Languages", "aliases": ["python", "python3"]},
    "Java": {
        "category": "Programming Languages",
        "aliases": ["java", "core java", "java 8", "java 11", "java 17", "java 21"],
    },
    "C++": {"category": "Programming Languages", "aliases": ["c++", "cpp"]},
    "C": {
        "category": "Programming Languages",
        "aliases": ["c programming", "language c", "ansi c", "embedded c"],
        "standalone_c": True,  # Handled with safe context regex so stray 'c' never matches
    },
    "C#": {"category": "Programming Languages", "aliases": ["c#", "csharp"]},
    "JavaScript": {
        "category": "Programming Languages",
        "aliases": ["javascript", "js", "ecmascript", "es6", "es6+"],
    },
    "TypeScript": {"category": "Programming Languages", "aliases": ["typescript", "ts"]},
    "SQL": {"category": "Programming Languages", "aliases": ["sql", "t-sql", "pl/sql"]},
    "PHP": {"category": "Programming Languages", "aliases": ["php"]},
    "Go": {"category": "Programming Languages", "aliases": ["golang", "go language"]},
    "Rust": {"category": "Programming Languages", "aliases": ["rust", "rustlang"]},
    "Kotlin": {"category": "Programming Languages", "aliases": ["kotlin"]},
    "R": {"category": "Programming Languages", "aliases": ["r programming", "rstudio"]},
    "Bash": {
        "category": "Programming Languages",
        "aliases": ["bash", "shell scripting", "shell script"],
    },

    # Frontend & Web UI
    "HTML": {"category": "Frontend & Web UI", "aliases": ["html", "html5"]},
    "CSS": {"category": "Frontend & Web UI", "aliases": ["css", "css3"]},
    "React": {"category": "Frontend & Web UI", "aliases": ["react", "reactjs", "react.js"]},
    "Next.js": {"category": "Frontend & Web UI", "aliases": ["next.js", "nextjs"]},
    "Angular": {"category": "Frontend & Web UI", "aliases": ["angular", "angularjs"]},
    "Vue.js": {"category": "Frontend & Web UI", "aliases": ["vue", "vue.js", "vuejs"]},
    "Tailwind CSS": {
        "category": "Frontend & Web UI",
        "aliases": ["tailwind", "tailwind css", "tailwindcss"],
    },
    "Bootstrap": {"category": "Frontend & Web UI", "aliases": ["bootstrap"]},
    "Responsive Design": {
        "category": "Frontend & Web UI",
        "aliases": ["responsive design", "responsive web", "mobile-first", "media queries"],
    },
    "Figma": {"category": "Frontend & Web UI", "aliases": ["figma", "ui/ux", "ui ux"]},

    # Backend & Core CS
    "Flask": {"category": "Backend & Core CS", "aliases": ["flask"]},
    "Django": {"category": "Backend & Core CS", "aliases": ["django"]},
    "FastAPI": {"category": "Backend & Core CS", "aliases": ["fastapi", "fast api"]},
    "Node.js": {"category": "Backend & Core CS", "aliases": ["node.js", "nodejs", "node js"]},
    "Express": {"category": "Backend & Core CS", "aliases": ["express.js", "expressjs", "express js"]},
    "Spring Boot": {
        "category": "Backend & Core CS",
        "aliases": ["spring boot", "springboot", "spring framework", "spring mvc"],
    },
    "Hibernate": {"category": "Backend & Core CS", "aliases": ["hibernate", "jpa", "spring data jpa"]},
    "REST API": {
        "category": "Backend & Core CS",
        "aliases": ["rest api", "restful", "rest apis", "restful api", "restful apis", "api development"],
    },
    "GraphQL": {"category": "Backend & Core CS", "aliases": ["graphql"]},
    "Microservices": {"category": "Backend & Core CS", "aliases": ["microservices", "microservice"]},
    "OOP": {
        "category": "Backend & Core CS",
        "aliases": ["oop", "oops", "object oriented", "object-oriented"],
    },
    "Data Structures": {
        "category": "Backend & Core CS",
        "aliases": ["data structures", "dsa", "algorithms", "data structures & algorithms"],
    },
    "System Design": {
        "category": "Backend & Core CS",
        "aliases": ["system design", "software architecture", "design patterns"],
    },
    "Operating Systems": {
        "category": "Backend & Core CS",
        "aliases": ["operating systems", "os concepts", "multithreading", "concurrency"],
    },
    "DBMS": {"category": "Backend & Core CS", "aliases": ["dbms", "database management", "normalization"]},

    # Databases
    "SQLite": {"category": "Databases", "aliases": ["sqlite", "sqlite3"]},
    "MySQL": {"category": "Databases", "aliases": ["mysql"]},
    "PostgreSQL": {"category": "Databases", "aliases": ["postgresql", "postgres"]},
    "MongoDB": {"category": "Databases", "aliases": ["mongodb", "mongo"]},
    "Oracle DB": {"category": "Databases", "aliases": ["oracle database", "oracle sql", "oracle db"]},
    "Redis": {"category": "Databases", "aliases": ["redis"]},
    "Firebase": {"category": "Databases", "aliases": ["firebase", "firestore"]},

    # AI, ML & Data Science
    "Machine Learning": {
        "category": "AI, ML & Data Science",
        "aliases": ["machine learning", "ml model", "ml models", "supervised learning", "unsupervised learning"],
    },
    "Data Science": {
        "category": "AI, ML & Data Science",
        "aliases": ["data science", "data scientist", "predictive analytics", "data modeling"],
    },
    "Deep Learning": {
        "category": "AI, ML & Data Science",
        "aliases": ["deep learning", "neural networks", "cnn", "rnn", "transformers"],
    },
    "NLP": {
        "category": "AI, ML & Data Science",
        "aliases": ["nlp", "natural language processing", "tf-idf", "tfidf", "nltk", "text mining"],
    },
    "spaCy": {"category": "AI, ML & Data Science", "aliases": ["spacy"]},
    "Scikit-Learn": {
        "category": "AI, ML & Data Science",
        "aliases": ["scikit-learn", "scikit learn", "sklearn"],
    },
    "TensorFlow": {"category": "AI, ML & Data Science", "aliases": ["tensorflow", "keras"]},
    "PyTorch": {"category": "AI, ML & Data Science", "aliases": ["pytorch"]},
    "OpenCV": {"category": "AI, ML & Data Science", "aliases": ["opencv", "computer vision"]},
    "Pandas": {"category": "AI, ML & Data Science", "aliases": ["pandas"]},
    "NumPy": {"category": "AI, ML & Data Science", "aliases": ["numpy"]},
    "Matplotlib": {"category": "AI, ML & Data Science", "aliases": ["matplotlib"]},
    "Seaborn": {"category": "AI, ML & Data Science", "aliases": ["seaborn"]},
    "Power BI": {"category": "AI, ML & Data Science", "aliases": ["power bi", "powerbi"]},
    "Tableau": {"category": "AI, ML & Data Science", "aliases": ["tableau"]},
    "Excel": {
        "category": "AI, ML & Data Science",
        "aliases": ["excel", "ms excel", "microsoft excel", "pivot tables", "vlookup"],
    },
    "Statistics": {
        "category": "AI, ML & Data Science",
        "aliases": ["statistics", "statistical analysis", "probability", "hypothesis testing", "regression"],
    },
    "Data Visualization": {
        "category": "AI, ML & Data Science",
        "aliases": ["data visualization", "dashboards", "data storytelling", "eda", "exploratory data analysis"],
    },
    "Jupyter": {"category": "AI, ML & Data Science", "aliases": ["jupyter", "jupyter notebook", "google colab"]},
    "ETL": {"category": "AI, ML & Data Science", "aliases": ["etl", "data pipeline", "data pipelines", "data cleaning"]},

    # Cloud & DevOps
    "Docker": {"category": "Cloud & DevOps", "aliases": ["docker", "containers", "containerization"]},
    "Kubernetes": {"category": "Cloud & DevOps", "aliases": ["kubernetes", "k8s"]},
    "AWS": {"category": "Cloud & DevOps", "aliases": ["aws", "amazon web services", "ec2", "s3"]},
    "Azure": {"category": "Cloud & DevOps", "aliases": ["azure", "microsoft azure"]},
    "GCP": {"category": "Cloud & DevOps", "aliases": ["gcp", "google cloud"]},
    "Linux": {"category": "Cloud & DevOps", "aliases": ["linux", "ubuntu", "centos"]},
    "CI/CD": {"category": "Cloud & DevOps", "aliases": ["ci/cd", "cicd", "github actions", "jenkins"]},

    # Tools & Practices
    "Git": {"category": "Tools & Practices", "aliases": ["git", "github", "gitlab"]},
    "Testing": {"category": "Tools & Practices", "aliases": ["testing", "jest", "cypress", "selenium", "junit"]},
    "Unit Testing": {"category": "Tools & Practices", "aliases": ["unit testing", "pytest", "unittest"]},
    "Agile": {"category": "Tools & Practices", "aliases": ["agile", "scrum", "jira"]},
    "Communication": {"category": "Tools & Practices", "aliases": ["communication", "presentation", "stakeholder"]},
}


ACTION_VERBS: list[str] = [
    "built",
    "developed",
    "designed",
    "implemented",
    "engineered",
    "created",
    "optimized",
    "improved",
    "automated",
    "deployed",
    "analyzed",
    "architected",
    "led",
    "reduced",
    "increased",
    "integrated",
    "launched",
    "collaborated",
    "trained",
    "evaluated",
    "migrated",
    "debugged",
]


# Used strictly to generate real downloadable PDF resumes in samples/ for testing.
SAMPLE_RESUMES: dict[str, dict] = {
    "web_dev": {
        "id": "web_dev",
        "label": "Aarav Sharma — Web Developer",
        "role": "Web Developer",
        "filename": "sample_web_developer.pdf",
        "description": "Frontend & web engineering profile with HTML, CSS, JavaScript, React, Flask, and SQL.",
        "text": """AARAV SHARMA
Frontend & Web Developer | Belagavi, India
Email: aarav.sharma@example.com | Phone: +91 98765 43210
GitHub: github.com/aaravsharma | LinkedIn: linkedin.com/in/aaravsharma

SUMMARY
Detail-oriented Computer Science undergraduate passionate about building responsive, accessible web applications using HTML5, CSS3, JavaScript, React, and Python Flask.

TECHNICAL SKILLS
Frontend: HTML5, CSS3, JavaScript (ES6+), React.js, Tailwind CSS, Bootstrap, Responsive Design, Figma
Backend & Database: Python, Flask, REST API, SQL, MySQL
Tools: Git, GitHub, VS Code, Chrome DevTools

EDUCATION
Bachelor of Engineering (B.E.) in Computer Science & Engineering
Visvesvaraya Technological University | 2022 - 2026 | CGPA: 8.7 / 10

EXPERIENCE
Web Development Intern - BrightPixel Digital Solutions (May 2025 - Aug 2025)
- Developed 12+ responsive landing pages and reusable React UI components, improving mobile Lighthouse performance by 28%.
- Integrated REST API endpoints for user authentication and dynamic product filtering.
- Collaborated with designers in Figma and managed codebase versions via Git and GitHub.

PROJECTS
1. Smart Campus Portal (React, Flask, SQL)
- Built a full-stack student event and attendance portal serving 450+ students during college tech fest.
- Reduced manual event registration time by 60% using automated form validation and SQL reporting.

2. Weather & Air Quality Dashboard (HTML, CSS, JavaScript, REST API)
- Designed an interactive live weather web app with responsive grid layout and 5-day forecast charts.

CERTIFICATIONS
- Meta Front-End Developer Certificate (2025)
- Responsive Web Design Certification - freeCodeCamp (2024)
""",
    },
    "python_dev": {
        "id": "python_dev",
        "label": "Priya Nair — Python Developer",
        "role": "Python Developer",
        "filename": "sample_python_developer.pdf",
        "description": "Backend Python profile with Flask, Django, SQLite, REST API, OOP, and Linux.",
        "text": """PRIYA NAIR
Python Backend Developer | Bengaluru, India
Email: priya.nair@example.com | Phone: +91 98111 22334
GitHub: github.com/priyanair | LinkedIn: linkedin.com/in/priyanair

PROFILE
Final-year Computer Science student with hands-on experience building scalable Python web backends, REST APIs, automation scripts, and SQLite/PostgreSQL databases.

SKILLS
Languages: Python, SQL, HTML, CSS
Frameworks & Libraries: Flask, Django, Pandas, NumPy, OOP
Databases: SQLite, PostgreSQL, MySQL
Tools & DevOps: Git, GitHub, Linux, Docker, Unit Testing (pytest)

EDUCATION
Bachelor of Engineering (B.E.) in Computer Science & Engineering
VTU Belagavi | 2022 - 2026 | CGPA: 8.6 / 10

INTERNSHIP EXPERIENCE
Python Backend Intern - CodeCraft Labs (Jan 2026 - Apr 2026)
- Implemented Flask and Django REST API endpoints for an internal inventory management tool handling 2,500+ requests daily.
- Automated CSV data ingestion into SQLite databases, saving 6 hours of manual work weekly.
- Wrote pytest unit tests increasing backend coverage from 52% to 84%.

PROJECTS
1. AI Resume Analyzer API (Python, Flask, PyPDF2, spaCy, Scikit-Learn, SQLite)
- Engineered a document extraction and NLP skill matching backend with SQLite history tracking.
2. Expense Tracker Web App (Python, Django, SQL, Docker)
- Built a multi-user expense tracking system with REST API endpoints and monthly analytics.

CERTIFICATIONS
- PCAP: Certified Associate in Python Programming (2025)
""",
    },
    "data_analyst": {
        "id": "data_analyst",
        "label": "Rohan Verma — Data Analyst",
        "role": "Data Analyst",
        "filename": "sample_data_analyst.pdf",
        "description": "BI & analytics profile highlighting SQL, Python, Pandas, Data Science, Excel, and Power BI.",
        "text": """ROHAN VERMA
Data Analyst & BI Enthusiast | Bengaluru, India
Email: rohan.verma@example.com | Phone: +91 91234 56789
LinkedIn: linkedin.com/in/rohanverma | GitHub: github.com/rohanverma

OBJECTIVE
Analytical Computer Science graduate skilled in SQL, Python, Data Science, Pandas, Excel, and Power BI seeking a Data Analyst role to drive data-informed business decisions.

TECHNICAL SKILLS
Analytics & BI: SQL, Microsoft Excel (Pivot Tables, VLOOKUP), Power BI, Tableau, Data Visualization
Data Science & Programming: Python, Data Science, Pandas, NumPy, Matplotlib, Seaborn, Jupyter Notebook
Core Concepts: Statistics, Hypothesis Testing, Exploratory Data Analysis (EDA), ETL

EDUCATION
Bachelor of Computer Applications (BCA)
Christ University | 2022 - 2025 | CGPA: 8.9 / 10

EXPERIENCE
Data Analytics Trainee - InsightMetrics Analytics (Jun 2025 - Dec 2025)
- Cleaned and analyzed 150,000+ e-commerce transaction records using Python (Pandas, NumPy) and SQL.
- Built interactive Power BI executive dashboards tracking regional revenue, churn, and KPI trends.
- Improved weekly reporting turnaround time by 45% through automated SQL queries and ETL pipelines.

PROJECTS
1. Retail Sales & Customer Churn Analysis (Python, Pandas, SQL, Power BI, Data Science)
- Identified top 3 customer churn drivers across 12,000 customer accounts using statistical correlation.
2. Healthcare Trend Explorer (Python, Matplotlib, Seaborn, Excel)
- Created interactive visual reports summarizing multi-year regional trends.

CERTIFICATIONS
- Google Data Analytics Professional Certificate (2025)
""",
    },
    "aiml_engineer": {
        "id": "aiml_engineer",
        "label": "Ananya Iyer — AI/ML Engineer",
        "role": "AI/ML Engineer",
        "filename": "sample_aiml_engineer.pdf",
        "description": "AI/ML & NLP profile featuring Machine Learning, Data Science, spaCy, Scikit-Learn, and PyTorch.",
        "text": """ANANYA IYER
AI & Machine Learning Engineer | Chennai, India
Email: ananya.iyer@example.com | Phone: +91 98400 67890
GitHub: github.com/ananyaiyer | LinkedIn: linkedin.com/in/ananyaiyer

OBJECTIVE
Aspiring AI/ML Engineer experienced in Machine Learning, Data Science, NLP pipelines using spaCy and Scikit-Learn, and deploying end-to-end model APIs with Flask.

TECHNICAL SKILLS
AI & NLP: Machine Learning, Data Science, Deep Learning, NLP, spaCy, Scikit-Learn, PyTorch, TF-IDF, Statistics
Data Stack: Python, Pandas, NumPy, Matplotlib, Jupyter Notebook, SQL
Deployment & Tools: Flask, Docker, Git, GitHub

EDUCATION
Bachelor of Engineering (B.E.) in Artificial Intelligence & Data Science
Anna University | 2022 - 2026 | CGPA: 9.0 / 10

EXPERIENCE
ML Research Intern - NeuroSpark Labs (May 2025 - Aug 2025)
- Trained and evaluated text classification models using spaCy, Scikit-Learn, and PyTorch on 80,000+ labeled articles, improving F1-score by 14%.
- Deployed a REST inference service using Flask and Docker for internal testing.

PROJECTS
1. Resume Skill Matcher & Ranking Engine (Python, spaCy, NLP, Scikit-Learn, Flask)
- Built a TF-IDF cosine similarity pipeline to compare candidate resumes with job descriptions.
2. Customer Churn Prediction System (Python, Data Science, Pandas, NumPy, Scikit-Learn)
- Engineered features and compared Random Forest and Logistic Regression models achieving 89% ROC-AUC.

CERTIFICATIONS
- DeepLearning.AI Machine Learning Specialization (2025)
""",
    },
    "software_dev": {
        "id": "software_dev",
        "label": "Karthik Reddy — Software Developer",
        "role": "Software Developer",
        "filename": "sample_software_developer.pdf",
        "description": "Core CS profile with C, C++, Java, Python, Data Structures, OOP, SQL, and Git.",
        "text": """KARTHIK REDDY
Software Developer | Hyderabad, India
Email: karthik.reddy@example.com | Phone: +91 90000 12345
GitHub: github.com/karthikreddy | LinkedIn: linkedin.com/in/karthikreddy

SUMMARY
Computer Science & Engineering graduate with strong foundations in C, C++, Java, Python, Data Structures, Algorithms, OOP, and relational database design.

TECHNICAL SKILLS
Languages: C, C++, Java, Python, SQL, JavaScript
Core CS: Data Structures, Algorithms, OOP, DBMS, Operating Systems, System Design
Frameworks & Tools: Spring Boot, REST API, MySQL, Linux, Git, GitHub, Docker, Testing (JUnit)

EDUCATION
Bachelor of Engineering (B.E.) in Computer Science & Engineering
Guru Nanak Dev Engineering College, Bidar (VTU) | 2022 - 2026 | CGPA: 8.8 / 10

EXPERIENCE
Software Developer Intern - CloudBridge Systems (Jun 2025 - Dec 2025)
- Developed scalable backend modules in Java (Spring Boot) and Python handling 10,000+ daily API requests.
- Optimized C++ data processing routines and SQL queries, reducing average latency by 32%.
- Collaborated in an Agile Scrum team using Git, automated testing, and Linux deployment pipelines.

PROJECTS
1. Student Academic ERP Backend (Java, Spring Boot, MySQL, REST API)
- Engineered role-based attendance, grading, and reporting services supporting 1,200+ users.
2. Fast Graph Route Planner (C, C++, Data Structures, Algorithms)
- Implemented Dijkstra and A* shortest-path solvers with unit tests reducing runtime by 40%.

CERTIFICATIONS
- Oracle Certified Associate, Java SE Programmer (2025)
""",
    },
}
